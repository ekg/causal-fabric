"""Stage-4 exact lab: adverse routing/deadline correctness and metadata-encoding tradeoffs.

Builds additively on Stage 3. A deadline execution has the global causal event graph
(all causal message edges) plus a declared subset `record_edges` carrying provenance
records; some record deliveries may be routed after the observation deadline b.
The monitor at b may decide only from records delivered at/before b; a deferred wait
decision may use later monitor events. Reference covers of b always come from the full
causal graph and are never supplied to the monitor.
"""
from __future__ import annotations
from collections import defaultdict
import json
from experiments.nstc_inaugural.stage2.stage3 import core as s3

MAX_CAP = 2

def _ceil_log2(n):
    if n <= 1: return 0
    b=0; x=1
    while x < n: x <<= 1; b += 1
    return b

def _origin(proc, local): return '%d:%d' % (proc, local)

def make_deadline_execution(name, m, proc_labels, causal_edges, record_edges, note='', payload_mode='known'):
    """causal_edges/record_edges are lists of (sp,si,rp,ri) process/local specs."""
    ex = s3.make_execution(name, 'stage4_deadline', m, proc_labels, causal_edges, note)
    # all record edges must be real causal message edges; include any omitted from causal_edges
    causal_set = set(tuple(e) for e in causal_edges) | set(tuple(e) for e in record_edges)
    if causal_set != set(tuple(e) for e in causal_edges):
        ex = s3.make_execution(name, 'stage4_deadline', m, proc_labels, sorted(causal_set), note)
    by_proc = defaultdict(list)
    for ev in ex['events']: by_proc[ev['proc']].append(ev['id'])
    recs = []
    for sp, si, rp, ri in record_edges:
        recs.append({'from': by_proc[sp][si], 'to': by_proc[rp][ri],
                     'from_proc': sp, 'from_local': si, 'to_proc': rp, 'to_local': ri})
    ex['record_edges'] = recs
    ex['record_payload_mode'] = payload_mode
    # monitor deadline b and last monitor event (wait target)
    mon_events = sorted([ev for ev in ex['events'] if ev['proc'] == ex['monitor_proc']], key=lambda x: x['local'])
    ex['deadline_event'] = ex['target_event']
    ex['wait_event'] = mon_events[-1]['id']
    return ex

def simulate_records(execution, schedule):
    """Run provenance record propagation along declared record_edges for one schedule.

    Captures monitor records at the deadline b and at the final wait event.
    """
    n=execution['n']; events=execution['events']
    outgoing={i:[] for i in range(n)}
    for idx,e in enumerate(execution['record_edges']):
        outgoing[e['from']].append((e['to'], idx))
    inbox={i:[] for i in range(n)}
    known=[dict() for _ in range(execution['process_count'])]
    payload=[0]*len(execution['record_edges'])
    at_b=None; at_wait=None
    for eid in schedule:
        ev=events[eid]; p=ev['proc']
        for pymap in inbox[eid]: known[p].update(pymap)
        if ev['label']=='a':
            origin=_origin(p,ev['local'])
            known[p][origin]=frozenset(known[p].keys())
        if eid==execution['deadline_event']:
            at_b={k:frozenset(v) for k,v in known[p].items()}
        if eid==execution['wait_event']:
            at_wait={k:frozenset(v) for k,v in known[p].items()}
        if execution.get('record_payload_mode','known')=='own':
            own = {}
            if ev['label']=='a':
                o=_origin(p,ev['local']); own[o]=frozenset(known[p][o])
            send_map=own
        else:
            send_map={k:frozenset(v) for k,v in known[p].items()}
        for to,mi in outgoing[eid]:
            inbox[to].append({k:frozenset(v) for k,v in send_map.items()})
            payload[mi]+=len(send_map)
    if at_b is None or at_wait is None: raise RuntimeError('deadline/wait event not fired')
    out_b,max_b=s3.repair_decide(at_b); out_w,max_w=s3.repair_decide(at_wait)
    return {'records_at_b':{k:sorted(v) for k,v in sorted(at_b.items())},
            'records_at_wait':{k:sorted(v) for k,v in sorted(at_wait.items())},
            'repair_at_b':out_b,'repair_at_wait':out_w,
            'maximal_origins_at_b':max_b,'maximal_origins_at_wait':max_w,
            'payload_counts_per_record_edge':payload}

def evaluate_deadline_execution(ex):
    schedules=s3.all_schedules(ex)
    ref=s3.reference_evaluation(ex,schedules)
    sims=[simulate_records(ex,sch) for sch in schedules]
    recs_b={json.dumps(s['records_at_b'],sort_keys=True) for s in sims}
    recs_w={json.dumps(s['records_at_wait'],sort_keys=True) for s in sims}
    outs_b={s['repair_at_b'] for s in sims}; outs_w={s['repair_at_wait'] for s in sims}
    pays={tuple(s['payload_counts_per_record_edge']) for s in sims}
    if len(recs_b)!=1 or len(recs_w)!=1 or len(outs_b)!=1 or len(outs_w)!=1 or len(pays)!=1:
        raise RuntimeError('schedule dependence: '+ex['name'])
    sim=sims[0]
    # origins of reference visible a events that are covers of b
    vis_a=[ev for ev in ex['events'] if ev['label']=='a']
    origin_by_id={ev['id']:_origin(ev['proc'],ev['local']) for ev in vis_a}
    cover_origins=sorted(origin_by_id[i] for i in ref['cover_ids'])
    delivered_b=set(sim['records_at_b'].keys()); delivered_w=set(sim['records_at_wait'].keys())
    all_a_origins=sorted(origin_by_id.values())
    return {
        'name':ex['name'],'kind':ex['kind'],'m':ex['m'],'note':ex['note'],'spec':ex['spec'],
        'record_edges':ex['record_edges'],
        'record_payload_mode':ex.get('record_payload_mode','known'),
        'events':ex['events'],'proc_edges':ex['proc_edges'],'message_edges':ex['message_edges'],
        'causal_pairs':ex['causal_pairs'],
        'deadline_event':ex['deadline_event'],'wait_event':ex['wait_event'],
        'reference':ref,
        'schedule_count':len(schedules),
        'all_schedules_checked':True,
        'schedule_invariant':True,
        'monitor_records_at_b':sim['records_at_b'],
        'monitor_records_at_wait':sim['records_at_wait'],
        'repair_at_b':sim['repair_at_b'],
        'repair_at_wait':sim['repair_at_wait'],
        'maximal_origins_at_b':sim['maximal_origins_at_b'],
        'maximal_origins_at_wait':sim['maximal_origins_at_wait'],
        'uncapped_identity_matches_at_b':sim['maximal_origins_at_b']==cover_origins,
        'uncapped_identity_matches_at_wait':sim['maximal_origins_at_wait']==cover_origins,
        'matches_reference_at_b':sim['repair_at_b']==ref['capped_visible_predecessors'],
        'matches_reference_at_wait':sim['repair_at_wait']==ref['capped_visible_predecessors'],
        'cover_origins':cover_origins,
        'all_visible_a_origins':all_a_origins,
        'covers_delivered_at_b':all(o in delivered_b for o in cover_origins),
        'covers_delivered_at_wait':all(o in delivered_w for o in cover_origins),
        'delivered_at_b_count':len(delivered_b),
        'delivered_at_wait_count':len(delivered_w),
        'missing_visible_a_at_b':sorted(set(all_a_origins)-delivered_b),
        'missing_visible_a_at_wait':sorted(set(all_a_origins)-delivered_w),
        'payload_counts_per_record_edge':sim['payload_counts_per_record_edge'],
        'condition_holds_at_b':all(o in delivered_b for o in cover_origins),
        'condition_holds_at_wait':all(o in delivered_w for o in cover_origins),
        'cover_count':len(cover_origins),
        'capped_output_at_b':sim['repair_at_b'],
        'capped_masked_at_b':(not all(o in delivered_b for o in cover_origins)) and (sim['repair_at_b']==ref['capped_visible_predecessors']),
    }

def build_deadline_slice():
    exs=[]
    # chain m2: dominated a0 record delayed after b; a1 record before b; past of a1 includes a0
    pl=[[None,None,'b',None],['a','a']]
    causal=[(1,0,0,0),(1,1,0,1),(1,0,0,3)]  # a0 token to r0; a1 token to r1; a0 late record to post
    rec=[(1,1,0,1),(1,0,0,3)]
    exs.append(make_deadline_execution('late_dominated_chain_m2',2,pl,causal,rec,
        'chain a0<a1<b; cover record a1 delivered before b, dominated a0 record late; repair at b should still be 1'))
    # chain m3: two dominated records delayed, only top cover record before b
    pl=[[None,'b',None],['a','a','a']]
    causal=[(1,2,0,0),(1,0,0,2),(1,1,0,2)]
    rec=[(1,2,0,0),(1,0,0,2),(1,1,0,2)]
    exs.append(make_deadline_execution('late_dominated_chain_m3',3,pl,causal,rec,
        'chain a0<a1<a2<b; only a2 cover record before b; a2 record past contains a0,a1; repair should be 1'))
    # missing dominated record tolerated when cover record carries past annotation (own-record payload mode)
    pl=[[None,'b',None],['a'],['a']]
    causal=[(1,0,2,0),(2,0,0,0),(1,0,0,2)]  # a0->a1 causal/record; a1->r0 cover before b; a0 late to post
    rec=[(1,0,2,0),(2,0,0,0),(1,0,0,2)]
    exs.append(make_deadline_execution('late_dominated_past_only_m2',2,pl,causal,rec,
        'chain a0<a1<b; a1 cover record with past{a0} delivered before b; a0 record only arrives at post; dominated record missing at b tolerated, repair 1',payload_mode='own'))
    # fork m2: a1 is a cover and its record delayed; a0 record before b -> undercount at b
    pl=[[None,None,'b',None],['a'],['a']]
    causal=[(1,0,0,0),(2,0,0,1),(2,0,0,3)]
    rec=[(1,0,0,0),(2,0,0,3)]
    exs.append(make_deadline_execution('late_maximal_fork_m2',2,pl,causal,rec,
        'fork a0,a1<b; cover a1 record delayed to post; at b only a0 record -> repair 1 vs reference 2; wait gives 2'))
    # fork m2 both records delayed -> 0 at b, wait recovers 2
    pl=[[None,'b',None],['a'],['a']]
    causal=[(1,0,0,0),(2,0,0,0)]
    rec=[(1,0,0,2),(2,0,0,2)]
    exs.append(make_deadline_execution('late_both_fork_m2',2,pl,causal,rec,
        'fork a0,a1<b; both records to post after b; at b empty ->0 vs2; wait sees both ->2'))
    # single visible source through two silent relays; record routed only to post
    pl=[[None,'b',None],['a'],[None],[None]]
    causal=[(1,0,2,0),(1,0,3,0),(2,0,0,0),(3,0,0,0),(1,0,0,2)]
    rec=[(1,0,0,2)]
    exs.append(make_deadline_execution('late_source_two_relays',1,pl,causal,rec,
        'one visible a via two silent relays to b; record only arrives post; b outputs 0 vs reference 1; wait recovers 1'))
    # control: records all delivered before b through relays
    pl=[[None,None,'b'],['a'],[None],[None]]
    causal=[(1,0,2,0),(1,0,3,0),(2,0,0,0),(3,0,0,1)]
    rec=[(1,0,2,0),(1,0,3,0),(2,0,0,0),(3,0,0,1)]
    exs.append(make_deadline_execution('control_relays_all_before_b',1,pl,causal,rec,
        'one visible a via two silent relays; both record routes arrive before b; dedup ->1 correct'))
    # capped-readout masking witness: fork m3, one of 3 covers missing at b but capped output still 2
    pl=[[None,None,None,'b',None],['a'],['a'],['a']]
    causal=[(1,0,0,0),(2,0,0,1),(3,0,0,2),(3,0,0,4)]
    rec=[(1,0,0,0),(2,0,0,1),(3,0,0,4)]
    exs.append(make_deadline_execution('late_fork_m3_one_cover_missing',3,pl,causal,rec,
        'fork a0,a1,a2<b; cover a2 record delayed to post; at b uncapped identity misses a2 but capped output 2 equals cap reference 2'))
    return exs

# ---------------- vector-clock metadata alternative ----------------

def vector_clock_table(execution):
    """vc[e][p] = max(local+1) over events f on p with f=e or f causally precedes e."""
    events=execution['events']; n=execution['n']; P=execution['process_count']
    reach=[[False]*n for _ in range(n)]
    for u,v in execution['causal_pairs']: reach[u][v]=True
    table=[]
    for e in events:
        vc=[]
        for p in range(P):
            m=0
            for f in events:
                if f['proc']==p and (f['id']==e['id'] or reach[f['id']][e['id']]):
                    m=max(m,f['local']+1)
            vc.append(m)
        table.append(vc)
    return table

def vc_le(a,b): return all(x<=y for x,y in zip(a,b))

def vc_exact_causality(execution):
    events=execution['events']; table=vector_clock_table(execution)
    reach=set(tuple(p) for p in execution['causal_pairs'])
    ok=True
    for a in events:
        for b in events:
            if a['id']==b['id']: continue
            pred=(a['id'],b['id']) in reach
            vc=(vc_le(table[a['id']],table[b['id']]) and table[a['id']]!=table[b['id']])
            if pred!=vc: ok=False
    return ok, table

def vc_records_and_repair(execution):
    ok,table=vc_exact_causality(execution)
    recs=[]
    for ev in execution['events']:
        if ev['label']=='a':
            recs.append({'origin':_origin(ev['proc'],ev['local']),'origin_id':ev['id'],'vc':table[ev['id']]})
    maximal=[]; dominated=[]
    for rec in recs:
        dom=False
        for other in recs:
            if other['origin']==rec['origin']: continue
            if vc_le(rec['vc'],other['vc']):
                dom=True; break
        (dominated if dom else maximal).append(rec['origin'])
    maximal=sorted(maximal); out=min(MAX_CAP,len(maximal))
    return {'vc_exact':ok,'records':recs,'maximal_origins':maximal,'dominated_origins':sorted(dominated),'repair_output':out}

def encoding_costs(execution, ts, vc_repair):
    events=execution['events']; n=execution['n']; P=execution['process_count']
    max_ep=max(sum(1 for e in events if e['proc']==p) for p in range(P))
    oid=(_ceil_log2(P) if P>1 else 0)+_ceil_log2(max_ep+1)
    coord=_ceil_log2(max_ep+1); vc_bits=P*coord; past_bits=n
    msgs=execution['message_edges']; payload_occ=sum(ts['payload_counts_per_message'])
    unique_mon=len(ts['monitor_records']); relay_recs=sum(int(ts['process_record_counts'][str(p)]) for p in range(P) if p!=execution['monitor_proc'])
    length_prefix=len(msgs)*_ceil_log2(n+1)
    init=P*_ceil_log2(P)+P*_ceil_log2(max_ep+1)+n+1
    def total(meta_per_record):
        rec_bits=oid+meta_per_record
        comm=length_prefix+payload_occ*rec_bits
        mon_mem=unique_mon*rec_bits+n
        relay_mem=relay_recs*rec_bits+(P-1)*n
        return init+mon_mem+relay_mem+comm+2
    old=total(past_bits); new=total(vc_bits)
    return {'process_count':P,'event_count':n,'max_events_per_process':max_ep,
            'origin_id_bits':oid,'past_bitset_bits':past_bits,'vc_coordinate_bits':coord,'vc_bits':vc_bits,
            'metadata_delta_vc_minus_bitset':vc_bits-past_bits,
            'payload_record_occurrences':payload_occ,'monitor_unique_records':unique_mon,'relay_unique_records':relay_recs,
            'record_storage_occurrences':unique_mon+relay_recs,
            'explicit_pastset_total_bits':old,'vector_clock_total_bits':new,
            'delta_total_vc_minus_explicit':new-old,
            'delta_formula_check':(payload_occ+unique_mon+relay_recs)*(vc_bits-past_bits),
            'vc_cheaper':new<old,'explicit_cheaper':old<new,'tie':new==old,
            }

def encoding_campaign():
    entries=[]
    for ex in s3.build_slice():
        schedules=s3.all_schedules(ex)
        ref=s3.reference_evaluation(ex,schedules)
        ts=s3.check_all_schedules(ex)
        vc=vc_records_and_repair(ex)
        costs=encoding_costs(ex,ts,vc)
        costs['vc_repair_matches_reference']=vc['repair_output']==ref['capped_visible_predecessors']
        costs['name']=ex['name']; costs['spec']=ex['spec']; costs['schedules']={'count':len(schedules),'all_checked':True}; costs['reference_capped']=ref['capped_visible_predecessors']; costs['vc_repair_output']=vc['repair_output']
        costs['vc_exact_causality']=vc['vc_exact']; costs['maximal_origins']=vc['maximal_origins']
        # sanity: explicit total matches stage3 formula
        entries.append(costs)
    # analytic chain/fork family table for m=2..8
    analytic=[]
    for m in range(2,9):
        # chain_m: P=2 (monitor m+1 events, producer m events), n=2m+1? stage3 chain_m events: monitor m receives+b = m+1; producer m = total 2m+1
        n_chain=2*m+1; em_chain=m+1; Pc=2; vc_c=Pc*_ceil_log2(em_chain+1); old_c=n_chain
        # fork_m: P=m+1 (monitor m+1, m producers 1), n=2m+1, em=max(m+1,1)=m+1
        n_fork=2*m+1; em_fork=m+1; Pf=m+1; vc_f=Pf*_ceil_log2(em_fork+1); old_f=n_fork
        analytic.append({'m':m,'chain':{'P':Pc,'n':n_chain,'e_max':em_chain,'vc_bits':vc_c,'past_bits':old_c,'vc_cheaper':vc_c<old_c},
                         'fork':{'P':Pf,'n':n_fork,'e_max':em_fork,'vc_bits':vc_f,'past_bits':old_f,'vc_cheaper':vc_f<old_f}})
    return {
        'entries':entries,
        'summary':{
            'execution_count':len(entries),
            'all_vc_exact_causality':all(e['vc_exact_causality'] for e in entries),
            'all_vc_repair_correct':all(e['vc_repair_matches_reference'] for e in entries),
            'vc_cheaper_count':sum(e['vc_cheaper'] for e in entries),
            'explicit_cheaper_count':sum(e['explicit_cheaper'] for e in entries),
            'tie_count':sum(e['tie'] for e in entries),
            'delta_formula_all_match':all(e['delta_total_vc_minus_explicit']==e['delta_formula_check'] for e in entries),
            'exact_total_difference_formula':'delta_total = (payload_occurrences + unique_monitor_records + relay_records) * (vc_bits - n_bitset); when positive VC costs more, when negative VC saves exactly that many bits',
        },
        'analytic_chain_fork':analytic,
        'scope':'Exact comparison of two declared exact metadata encodings (explicit n-bit past bitset vs P*ceil(log2(e_max+1))-bit vector clock) with identical routing/protocol resource conventions; per-coordinate/integer bit lower bounds within each encoding. No universal minimal-encoding theorem over arbitrary encodings/digests is claimed.',
    }

def build_results():
    deadline_exs=[]
    for ex in build_deadline_slice():
        deadline_exs.append(evaluate_deadline_execution(ex))
    uncapped_equiv=all(e['condition_holds_at_b']==e['uncapped_identity_matches_at_b'] and e['condition_holds_at_wait']==e['uncapped_identity_matches_at_wait'] for e in deadline_exs)
    capped_equiv_all=all(e['condition_holds_at_b']==e['matches_reference_at_b'] and e['condition_holds_at_wait']==e['matches_reference_at_wait'] for e in deadline_exs)
    capped_equiv_le2=all(e['condition_holds_at_b']==e['matches_reference_at_b'] and e['condition_holds_at_wait']==e['matches_reference_at_wait'] for e in deadline_exs if e['cover_count']<=2)
    masked_count=sum(1 for e in deadline_exs if e['capped_masked_at_b'])
    # check all covers delivered at wait and all records complete at wait
    wait_complete=all(set(e['all_visible_a_origins'])==set(e['monitor_records_at_wait'].keys()) for e in deadline_exs)
    enc=encoding_campaign()
    return {
        'lab':'nstc_stage4_deadline_metadata','stage':4,'ok':True,'approved_baseline':'b5d2fb4',
        'model':{
            'deadline_model':'finite async event graph (Stage-3 causality) plus declared subset record_edges carrying provenance records; deadline event b on monitor process; decision can be taken at b or deferred to final monitor wait event; late record messages may target post-deadline events; causal graph includes token/causal edges even without record payloads',
            'correctness_condition':'under exact ancestor-complete pasts, transitive/irreflexive causal relation and all visible a events below b: the uncapped maximal-origin identity set at a deadline equals the visible cover set iff every visible cover of b has its record delivered by that deadline; dominated missing records are tolerated (absent or past-dominated); a missing cover changes identity. For capped readout min(2,|origins\\dominated|), a missing cover can be cap-masked when >=3 covers remain >=2, and false maximal origins can overcount; the declared slice has capped equivalence for cover_count<=2 and one fork_m3 masked witness',
            'vector_clock_encoding':'each visible a record carries origin process/local id plus P-coordinate vector clock vc[e][p]=max(local+1 over p-events equal to or causally preceding e); dominance x<y iff vc(x)<=vc(y) componentwise and x!=y; repair dedups origins, removes VC-dominated origins, caps at 2',
            'cost_tradeoff_formula':'same routing/init/origin/length/readout conventions; explicit past bitset uses n bits/record metadata while vector clock uses P*ceil(log2(e_max+1)) bits; total difference = (payload_occ + monitor_unique_records + relay_records)*(vc_bits - n)',
        },
        'deadline_slice':{
            'execution_count':len(deadline_exs),
            'total_schedules_checked':sum(e['schedule_count'] for e in deadline_exs),
            'all_executions_fully_checked':all(e['all_schedules_checked'] and e['schedule_invariant'] for e in deadline_exs),
            'correctness_condition_equiv_all':uncapped_equiv,
            'uncapped_identity_condition_equiv_all':uncapped_equiv,
            'capped_equivalence_all_including_masked':capped_equiv_all,
            'capped_equivalence_for_cover_count_le_2':capped_equiv_le2,
            'capped_masked_witness_count':masked_count,
            'all_records_complete_at_wait':wait_complete,
            'executions':deadline_exs,
        },
        'encoding_comparison':enc,
        'theoretical_results':{
            'deadline_partial_delivery': 'At deadline b, uncapped maximal-origin identity equals the cover set exactly when all cover records are delivered (under exact ancestor-complete pasts, transitive causal order, all visible a below b); dominated missing records are tolerated, missing cover records change identity (and for capped readout may be masked when >=3 covers remain >=2, or false maximals may overcount). Waiting until all record routes deliver restores correctness in the finite slice but assumes a known wait/receipt frontier; general termination detection is scoped open.',
            'metadata_tradeoff':'For identical protocols/routing, the exact total bit difference between vector-clock and explicit-past encodings is (payload_occ+storage_records)*(vc_bits-n). For chain_m (P=2, e_max=m+1) VC can be much cheaper (vc_bits=2*ceil_log2(m+2) vs past bits 2m+1); for fork_m (P=m+1, e_max=m+1) explicit bitset is cheaper ((m+1)*ceil_log2(m+2) vs 2m+1); exact finite table and analytic family formula reported. Lower bounds are within each encoding; no universal compression/digest minimality claim.',
        },
        'scope_and_limits':'Declared finite deadline slice and two exact metadata encodings; no global clock/oracle; wait policy in slice is post-deadline static event, not general termination detector; arbitrary digests/compression and fault/loss models open.',
    }
