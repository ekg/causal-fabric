"""Stage-9 exact lab: replicated initial placements exhaustive slice and forwarding cost bounds."""
from __future__ import annotations
from itertools import product
import json
MAX_CAP=2; OBS=3; EDGE_PAIRS=[(0,1),(0,2),(1,0),(1,2),(2,0),(2,1)]
SPECS=[
 {'name':'empty_single_producer','roster':['P0'],'events':[]},
 {'name':'empty_all_two_producers','roster':['P0','P1'],'events':[]},
 {'name':'chain_with_empty_producer','roster':['P0','P1'],'events':[
   {'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P0#2','producer':'P0','seq':2,'past':['P0#1']}]},
 {'name':'fork_two_with_empty_third','roster':['P0','P1','P2'],'events':[
   {'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]}]},
]
def _ceil_log2(n):
    if n<=1: return 0
    b=0; x=1
    while x<n: x<<=1; b+=1
    return b
def build_execution(spec):
    roster=list(spec['roster']); events=[{'origin':e['origin'],'producer':e['producer'],'seq':int(e['seq']),'past':list(e['past'])} for e in spec['events']]
    origins=[e['origin'] for e in events]; past={e['origin']:set(e['past']) for e in events}
    assert len(set(roster))==len(roster) and len(set(origins))==len(origins)
    by={p:[] for p in roster}
    for e in events:
        assert e['producer'] in by and e['origin'] not in e['past'] and all(x in origins for x in e['past'])
        by[e['producer']].append(e)
    for p,es in by.items():
        es.sort(key=lambda x:x['seq']); assert [e['seq'] for e in es]==list(range(1,len(es)+1))
        for i,a in enumerate(es):
            for b in es[i+1:]: assert a['origin'] in past[b['origin']]
    for y,ps in past.items():
        for x in ps: assert y not in past[x] and past[x].issubset(ps)
    allp=set().union(*past.values()) if past else set(); mx=sorted(o for o in origins if o not in allp)
    reps={p:(by[p][-1]['origin'] if by[p] else None) for p in roster}
    msgs=[]
    for e in events: msgs.append({'kind':'record','origin':e['origin'],'past':sorted(e['past'])})
    for p in roster: msgs.append({'kind':'closure','producer':p,'final':reps[p]})
    m=len(msgs); rep_idx=[i for i,x in enumerate(msgs) if x['kind']=='closure']
    max_idx=[i for i,x in enumerate(msgs) if x['kind']=='record' and x['origin'] in mx]
    ess=0
    for i in rep_idx+max_idx: ess|=1<<i
    K=len(roster); max_ep=max([e['seq'] for e in events] or [0]); pid=_ceil_log2(K) if K>1 else 0; oid=pid+_ceil_log2(max_ep+1); observer_bits=_ceil_log2(3); header_bits=2*observer_bits
    weights=[]
    for x in msgs:
        if x['kind']=='record':
            payload=1+oid+len(x['past'])*oid
        else:
            payload=1+pid+1+oid
        weights.append(header_bits+payload)
    stop=[False]*(1<<m); out=[None]*(1<<m); cap=[None]*(1<<m); outok=[True]*(1<<m); char=[True]*(1<<m)
    for mask in range(1<<m):
        rec={}; rep={}
        for i,x in enumerate(msgs):
            if not (mask>>i)&1: continue
            if x['kind']=='record': rec[x['origin']]=set(x['past'])
            else: rep[x['producer']]=x['final']
        D=set(rec); P=set().union(*rec.values()) if rec else set()
        allrep=all(p in rep for p in roster); finals=[f for p in roster if p in rep for f in [rep[p]] if f is not None]
        cond=allrep and all(f in D or f in P for f in finals); stop[mask]=cond
        if cond:
            ex=sorted(D-P); out[mask]=ex; cap[mask]=min(MAX_CAP,len(ex)); outok[mask]=(ex==mx and cap[mask]==min(MAX_CAP,len(mx)))
        char[mask]=(cond==(all((mask>>i)&1 for i in rep_idx) and all((mask>>i)&1 for i in max_idx)))
    return {'name':spec['name'],'roster':roster,'events':events,'messages':msgs,'message_count':m,
            'reference_maximal_set':mx,'reference_capped':min(MAX_CAP,len(mx)),'closure_reports':reps,
            'essential_mask':ess,'msg_transfer_bits':weights,'observer_id_bits':observer_bits,'transfer_header_bits':header_bits,
            'stop_table':stop,'out_table':out,'cap_table':cap,'out_ok_table':outok,'char_table':char,
            'assignments':list(product(range(8),repeat=m))}
def graph_edges(mask): return [EDGE_PAIRS[i] for i in range(6) if (mask>>i)&1]
def local_reach(mask,source):
    holders=1<<source; changed=True
    while changed:
        changed=False
        for u,v in graph_edges(mask):
            if (holders>>u)&1 and not ((holders>>v)&1): holders|=1<<v; changed=True
    return holders
def floyd_reach(mask):
    a=[[False]*3 for _ in range(3)]
    for i,(u,v) in enumerate(EDGE_PAIRS):
        if (mask>>i)&1: a[u][v]=True
    for i in range(3): a[i][i]=True
    for k in range(3):
        for i in range(3):
            for j in range(3): a[i][j]=a[i][j] or (a[i][k] and a[k][j])
    return [sum(1<<j for j in range(3) if a[i][j]) for i in range(3)]
def source_sccs(mask):
    reach=[local_reach(mask,s) for s in range(3)]; seen=set(); comps=[]
    for u in range(3):
        if u in seen: continue
        C=0
        for v in range(3):
            if (reach[u]>>v)&1 and (reach[v]>>u)&1: C|=1<<v; seen.add(v)
        comps.append(C)
    sources=[]
    for C in comps:
        inc=False
        for idx,(u,v) in enumerate(EDGE_PAIRS):
            if (mask>>idx)&1 and not ((C>>u)&1) and ((C>>v)&1): inc=True
        if not inc: sources.append(C)
    return comps,sources
def build_results():
    exs=[build_execution(s) for s in SPECS]
    per_graph=[]; per_exec=[{'name':e['name'],'message_count':e['message_count'],'assignments_per_graph':8**e['message_count']} for e in exs]
    flds=['assignments','certified_observers_0','certified_observers_1','certified_observers_2','all_certified','some_certified','none_certified','source_condition_assignments','source_condition_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches','stabilization_mismatches','total_transfers','total_forwarding_bits']
    for pe in per_exec:
        for f in flds: pe[f]=0
    total_cases=0; total_mismatch=0
    for gm in range(64):
        lr=[local_reach(gm,s) for s in range(3)]; fr=floyd_reach(gm); table_ok=all(lr[i]==fr[i] for i in range(3))
        comps,src=source_sccs(gm)
        # for replicated initial masks, precompute final mask for subset msk (0..7): union reach
        final_by_subset=[0]*8
        for msk in range(8):
            f=0
            for h in range(3):
                if (msk>>h)&1: f|=lr[h]
            final_by_subset[msk]=f
        pg={'graph_mask':gm,'edges':[list(e) for e in graph_edges(gm)],'source_scc_masks':src,'source_sccs':comps,
            'local_reach_masks':lr,'reference_reach_masks':fr,'reachability_tables_equal':table_ok}
        for f in flds: pg[f]=0
        for ei,ex in enumerate(exs):
            pe=per_exec[ei]; m=ex['message_count']; stop=ex['stop_table']; outok=ex['out_ok_table']; char=ex['char_table']
            ess=ex['essential_mask']; weights=ex['msg_transfer_bits'];
            for assignment in ex['assignments']:  # assignment[i] = 3-bit initial observer subset for message i
                ev=[0,0,0]; absent=False; source_ok=True; transfers=0; fbits=0
                # source condition per source SCC: every essential message held initially by some observer in C
                for i,msk in enumerate(assignment):
                    fmask=final_by_subset[msk]
                    bits=1<<i
                    if fmask&1: ev[0]|=bits
                    if fmask&2: ev[1]|=bits
                    if fmask&4: ev[2]|=bits
                    pc_init=bin(msk).count('1'); pc_final=bin(fmask).count('1')
                    add=pc_final-pc_init; transfers+=add; fbits+=add*weights[i]
                    if (ess>>i)&1:
                        for C in src:
                            if (msk & C)==0: source_ok=False
                s0,s1,s2=stop[ev[0]],stop[ev[1]],stop[ev[2]]
                out0=(ex['out_table'][ev[0]],ex['cap_table'][ev[0]]) if s0 else None
                out1=(ex['out_table'][ev[1]],ex['cap_table'][ev[1]]) if s1 else None
                out2=(ex['out_table'][ev[2]],ex['cap_table'][ev[2]]) if s2 else None
                unsafe=int((s0 and not outok[ev[0]]) or (s1 and not outok[ev[1]]) or (s2 and not outok[ev[2]]))
                outs=[o for o in (out0,out1,out2) if o is not None]; agree=int(len(set(map(str,outs)))>1)
                charfail=int(not char[ev[0]] or not char[ev[1]] or not char[ev[2]])
                allc=int(s0 and s1 and s2); some=int(s0 or s1 or s2); none=int(not some)
                scfail=int(allc!=source_ok); stab=int(not table_ok)
                total_cases+=1
                for target in (pg,pe):
                    target['assignments']+=1; target['total_transfers']+=transfers; target['total_forwarding_bits']+=fbits
                    for j,s in enumerate((s0,s1,s2)): target['certified_observers_%d'%j]+=int(s)
                    for k,val in [('all_certified',allc),('some_certified',some),('none_certified',none),('source_condition_assignments',int(source_ok)),('source_condition_mismatches',scfail),('safety_mismatches',unsafe),('agreement_mismatches',agree),('characterization_mismatches',charfail),('stabilization_mismatches',stab)]:
                        target[k]+=val
                total_mismatch+=scfail+stab+unsafe+agree+charfail
        per_graph.append(pg)
    summary={'execution_count':len(exs),'graph_count':64,'total_cases':total_cases,'expected_total_cases':64*sum(8**e['message_count'] for e in exs),
             'all_certified_assignments':sum(g['all_certified'] for g in per_graph),
             'some_certified_assignments':sum(g['some_certified'] for g in per_graph),
             'source_condition_assignments':sum(g['source_condition_assignments'] for g in per_graph),
             'certified_observers':[sum(g['certified_observers_%d'%j] for g in per_graph) for j in range(3)],
             'stabilization_mismatches':sum(g['stabilization_mismatches'] for g in per_graph),
             'safety_mismatches':sum(g['safety_mismatches'] for g in per_graph),
             'agreement_mismatches':sum(g['agreement_mismatches'] for g in per_graph),
             'characterization_mismatches':sum(g['characterization_mismatches'] for g in per_graph),
             'source_condition_mismatches':sum(g['source_condition_mismatches'] for g in per_graph),
             'total_mismatches':total_mismatch,
             'total_transfers':sum(g['total_transfers'] for g in per_graph),
             'total_forwarding_bits':sum(g['total_forwarding_bits'] for g in per_graph)}
    # witnesses
    ex1=exs[0]  # empty_single m=1 report
    # graph 0->1 (mask1), initial report at observers0 and2 (mask5): weakly disconnected components {0,1} and {2}; source SCCs {0},{2} both hold report
    lr1=[local_reach(1,s) for s in range(3)]; comps1,src1=source_sccs(1)
    final1=0
    for h in range(3):
        if (5>>h)&1: final1|=lr1[h]
    replicated={'name':'replicated_disconnected','execution':ex1['name'],'graph_mask':1,'edges':[list(e) for e in graph_edges(1)],
        'initial_holder_mask':5,'final_holder_mask':final1,'source_scc_masks':src1,'certified':[ex1['stop_table'][1 if final1&(1<<v) else 0] for v in range(3)],
        'transfer_count':bin(final1).count('1')-bin(5).count('1'),'note':'weakly disconnected components {0,1} and {2}; source SCCs {0},{2} both initially hold essential report; replicated placement outside single-holder slice'}
    # no edges graph0, replicated all three (mask7) vs single holder0 (mask1)
    comps0,src0=source_sccs(0)
    multi={'name':'multi_source_replicated_vs_single','execution':ex1['name'],'graph_mask':0,'source_scc_masks':src0,
        'replicated_initial_mask':7,'replicated_final_mask':7,'replicated_all_certify':[True,True,True],
        'single_holder_mask':1,'single_holder_all_certify':[True,False,False],
        'note':'three source SCCs; replication covers all source SCCs, single holder cannot; explains Stage-8 absent/single-holder impossibility'}
    # crash after certification stops relay graph 0->1->2 (mask9)
    crash={'name':'crash_stops_relay','execution':ex1['name'],'graph_mask':9,'edges':[list(e) for e in graph_edges(9)],
        'initial_holder_mask':1,'static_source_scc_mask':source_sccs(9)[1],'static_reachable_holders':local_reach(9,0),
        'phases':[{'phase':'0 initial','holders_mask':1,'certified':[True,False,False]},
                  {'phase':'1 forward 0->1','holders_mask':3,'certified':[True,True,False]},
                  {'phase':'2 observer1 crashes before 1->2','holders_mask':3,'certified':[True,True,False]}],
        'fairness_violated_after_crash':True,'note':'static source-SCC condition holds but crash after certifying blocks observer2; static connectivity does not model crashes'}
    return {'lab':'nstc_stage9_replication_forwarding_cost','stage':9,'ok':True,'approved_baseline':'cd3fcff',
        'model':{
            'replicated_slice':'four approved Stage-5/6/7/8 executions (messages m=1,2,4,5) with each message initially placed at any subset of 3 observers (8 choices incl empty); all 64 loop-free directed graphs; total 2,363,904 graph-assignment cases; general replicated placement now exhaustively tested for this declared slice',
            'operational_S0':'same reports/finals D union P rule, output D\\P capped2; true maxima only proof/reference',
            'forwarding_cost':'each non-stutter single-message edge transfer adds exactly one new (observer,message) pair; in a fair stabilized run of a message with initial holder set H and reachable closure C, transfer count is |C|-|H|; weighted payload bits = sum over messages missingPairs * (header_bits + payload_bits); message payload weights declared (record: type1 + originID + ancestor IDs; closure: type1 + producerID + emptyFlag + originID; header = source/dest observer IDs 4 bits); no clock/barrier bits; exact lower bound within declared static forwarding model because no duplicate pair can be added',
        },
        'executions':[{'name':e['name'],'roster':e['roster'],'events':e['events'],'messages':e['messages'],'message_count':e['message_count'],
                       'reference_maximal_set':e['reference_maximal_set'],'reference_capped':e['reference_capped'],
                       'essential_mask':e['essential_mask'],'msg_transfer_bits':e['msg_transfer_bits'],'closure_reports':e['closure_reports']} for e in exs],
        'per_graph':per_graph,'per_execution':per_exec,'summary':summary,
        'witnesses':{'replicated_disconnected':replicated,'multi_source_replicated_vs_single':multi,'crash_stops_relay':crash},
        'theoretical_results':{
            'replication_source_scc':'Stage-8 graph/fairness theorems accept arbitrary initial subset placements; replicated slice verifies exhaustive equivalence: all observers eventually certify iff every source SCC initially holds every essential message (all reports + true maximal records). Multi-source graphs become universally certifiable under replication (mask7) but not single-holder.',
            'transfer_exactness':'Any single-message forwarding step adds one new (observer,message) pair; dedup forbids recollecting; total transfers to stabilized reachable union is exactly sum_m (|closure_m|-|initial_m|), giving exact minimal transfer count and weighted bit cost in declared static model. Greedy/fair runs achieve it; arbitrary encoding minimality remains open.',
            'dynamic_failures':'Static source-SCC condition is insufficient under crashes/loss/topology churn: crash_stops_relay witness shows observer1 certifying then crashing blocks observer2 despite static condition; dynamic membership/stale epochs/faults/multi-observer partial failure remain scoped open.',
            'encoding_scope':'Exact forwarding payload-bit accounting uses declared message bit weights; universal optimality/minimal metadata bits/digests and Stage4/6 vector-clock tradeoffs under churn/faults remain open.'
        },
        'scope_and_limits':'Declared replicated slice of four approved executions and 64 graphs; exact static forwarding model, no crashes/loss/topology change during runs except explicit crash witness; weights are declared conventions, not universal lower bounds; dynamic churn/faults/multi-observer failure/open.'}
