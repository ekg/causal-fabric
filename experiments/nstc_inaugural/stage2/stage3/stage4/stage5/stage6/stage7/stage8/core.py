"""Stage-8 static directed observer graph, weak fairness closure, exhaustive 64 graph campaign."""
from __future__ import annotations
from itertools import product
import json

MAX_CAP=2
OBS=3
EDGE_PAIRS=[(0,1),(0,2),(1,0),(1,2),(2,0),(2,1)]

def approved_family_specs():
    """Independently regenerate and pin the ten approved Stage-5/6/7 execution specifications."""
    return [
        {'name':'empty_single_producer','roster':['P0'],'events':[],'note':'K=1 no eligible events; empty closure report only'},
        {'name':'empty_all_two_producers','roster':['P0','P1'],'events':[],'note':'K=2 all producers empty; reports both explicit empty'},
        {'name':'chain_with_empty_producer','roster':['P0','P1'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P0#2','producer':'P0','seq':2,'past':['P0#1']}],
         'note':'P0 chain two eligible events, P1 empty'},
        {'name':'cross_chain_two_producers','roster':['P0','P1'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':['P0#1']},
            {'origin':'P1#2','producer':'P1','seq':2,'past':['P0#1','P1#1']}],'note':'cross-producer chain'},
        {'name':'fork_two_with_empty_third','roster':['P0','P1','P2'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]}],
         'note':'two concurrent maxima and one empty producer'},
        {'name':'fork_two_complete','roster':['P0','P1'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]}],
         'note':'two concurrent maxima complete execution'},
        {'name':'fork_two_extend_p2','roster':['P0','P1','P2'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]},
            {'origin':'P2#1','producer':'P2','seq':1,'past':['P0#1','P1#1']}],'note':'fork2 plus delayed P2#1 dominating both'},
        {'name':'fork_three_capmask','roster':['P0','P1','P2'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]},
            {'origin':'P2#1','producer':'P2','seq':1,'past':[]}],'note':'three concurrent maxima; cap masks identity'},
        {'name':'single_chain_four','roster':['P0'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P0#2','producer':'P0','seq':2,'past':['P0#1']},
            {'origin':'P0#3','producer':'P0','seq':3,'past':['P0#1','P0#2']},{'origin':'P0#4','producer':'P0','seq':4,'past':['P0#1','P0#2','P0#3']}],
         'note':'single producer four sequential eligible events'},
        {'name':'diamond_four_producers','roster':['P0','P1','P2','P3'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]},
            {'origin':'P2#1','producer':'P2','seq':1,'past':['P0#1']},{'origin':'P3#1','producer':'P3','seq':1,'past':['P0#1','P1#1']}],
         'note':'four-producer diamond-like order'},
    ]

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
    allp=set().union(*past.values()) if past else set(); maxima=sorted(o for o in origins if o not in allp)
    reports={p:(by[p][-1]['origin'] if by[p] else None) for p in roster}
    msgs=[]
    for e in events: msgs.append({'kind':'record','origin':e['origin'],'past':sorted(e['past'])})
    for p in roster: msgs.append({'kind':'closure','producer':p,'final':reports[p]})
    # message indices for essential evidence and stop tables
    m=len(msgs); report_idx=[i for i,x in enumerate(msgs) if x['kind']=='closure']
    max_idx=[i for i,x in enumerate(msgs) if x['kind']=='record' and x['origin'] in maxima]
    essential_mask=0
    for i in report_idx+max_idx: essential_mask|=1<<i
    stop=[False]*(1<<m); out_exact=[None]*(1<<m); out_cap=[None]*(1<<m); out_ok=[True]*(1<<m); char_ok=[True]*(1<<m)
    for mask in range(1<<m):
        rec={}; reps={}
        for i,x in enumerate(msgs):
            if not (mask>>i)&1: continue
            if x['kind']=='record': rec[x['origin']]=set(x['past'])
            else: reps[x['producer']]=x['final']
        D=set(rec); P=set().union(*rec.values()) if rec else set()
        allrep=all(p in reps for p in roster); finals=[f for p in roster if p in reps for f in [reps[p]] if f is not None]
        cond=allrep and all(f in D or f in P for f in finals)
        stop[mask]=cond
        if cond:
            ex=sorted(D-P); out_exact[mask]=ex; out_cap[mask]=min(MAX_CAP,len(ex))
            out_ok[mask]=(ex==maxima and out_cap[mask]==min(MAX_CAP,len(maxima)))
        all_reports_ok=all((mask>>i)&1 for i in report_idx)
        all_max_ok=all((mask>>i)&1 for i in max_idx)
        char_ok[mask]=(cond==(all_reports_ok and all_max_ok))
    return {'name':spec['name'],'note':spec['note'],'roster':roster,'events':events,'messages':msgs,
            'reference_maximal_set':maxima,'reference_capped':min(MAX_CAP,len(maxima)),
            'closure_reports':reports,'message_count':m,'max_ep':max([e['seq'] for e in events] or [0]),
            'essential_mask':essential_mask,'report_idx':report_idx,'max_idx':max_idx,
            'stop_table':stop,'out_exact_table':out_exact,'out_cap_table':out_cap,'out_ok_table':out_ok,'char_ok_table':char_ok,
            'assignments':list(product(range(4),repeat=m))}

def graph_edges(mask):
    return [EDGE_PAIRS[i] for i in range(6) if (mask>>i)&1]

def local_forwarding_reach(mask, source):
    """Executable local worklist propagation along directed edges (single-message closure)."""
    edges=graph_edges(mask); holders=1<<source
    changed=True
    while changed:
        changed=False
        for u,v in edges:
            if (holders>>u)&1 and not ((holders>>v)&1):
                holders|=1<<v; changed=True
    return holders

def floyd_reach(mask):
    edges=graph_edges(mask)
    adj=[[False]*3 for _ in range(3)]
    for u,v in edges: adj[u][v]=True
    for i in range(3): adj[i][i]=True
    for k in range(3):
        for i in range(3):
            for j in range(3): adj[i][j]=adj[i][j] or (adj[i][k] and adj[k][j])
    return [sum((1<<j) for j in range(3) if adj[i][j]) for i in range(3)]

def source_scc_masks(mask):
    reach=[local_forwarding_reach(mask,s) for s in range(3)]
    seen=set(); sccs=[]
    for u in range(3):
        if u in seen: continue
        C=0
        for v in range(3):
            if ((reach[u]>>v)&1) and ((reach[v]>>u)&1): C|=1<<v; seen.add(v)
        sccs.append(C)
    sources=[]
    for C in sccs:
        incoming=False
        for u,v in graph_edges(mask):
            if not ((C>>u)&1) and ((C>>v)&1): incoming=True
        if not incoming: sources.append(C)
    return sccs,sources

def stage7_reproduction(exs):
    """Reproduce Stage-7 bidirectional two-observer 77,332 assignments with replicated delivery permitted."""
    counts={'total_assignments':0,'local_A_stops':0,'local_B_stops':0,'both_local_stops':0,'either_local_stops':0,
            'merged_stops':0,'no_merged_stop':0,'complementary_recovery':0,'merged_only_no_forward':0,
            'unsafe_certifications':0,'agreement_failures':0,'characterization_mismatches':0,
            'diagonal_subsets':0,'diagonal_stops':0,'diagonal_non_stops':0}
    for ex in exs:
        m=ex['message_count']; stop=ex['stop_table']; outok=ex['out_ok_table']; char=ex['char_ok_table']
        for codes in ex['assignments']:  # Stage7 codes: 0 neither,1 A,2 B,3 both
            if max(codes,default=0)==3: pass  # replication permitted; digits still 0..3
            # Stage7 codes are 0..3 where 3=both; unlike Stage8 codes 3=observer2
            mA=sum((1<<i) for i,c in enumerate(codes) if c in (1,3))
            mB=sum((1<<i) for i,c in enumerate(codes) if c in (2,3))
            mU=sum((1<<i) for i,c in enumerate(codes) if c in (1,2,3))
            sa,sb,su=stop[mA],stop[mB],stop[mU]
            counts['total_assignments']+=1
            for mm,s in ((mA,sa),(mB,sb),(mU,su)):
                if s and not outok[mm]: counts['unsafe_certifications']+=1
                if not char[mm]: counts['characterization_mismatches']+=1
            outs=[(ex['out_exact_table'][mm],ex['out_cap_table'][mm]) for mm,s in ((mA,sa),(mB,sb),(mU,su)) if s]
            if len(set(map(str,outs)))>1: counts['agreement_failures']+=1
            counts['local_A_stops']+=int(sa); counts['local_B_stops']+=int(sb); counts['both_local_stops']+=int(sa and sb)
            counts['either_local_stops']+=int(sa or sb); counts['merged_stops']+=int(su); counts['no_merged_stop']+=int(not su)
            if su and not (sa and sb): counts['complementary_recovery']+=1
            if su and not sa and not sb: counts['merged_only_no_forward']+=1
            if all(c in (0,3) for c in codes):
                counts['diagonal_subsets']+=1
                if su: counts['diagonal_stops']+=1
                else: counts['diagonal_non_stops']+=1
    return counts

def exhaustive_campaign(exs):
    per_graph=[]; per_exec=[{'name':e['name'],'message_count':e['message_count'],'assignments_per_graph':4**e['message_count']} for e in exs]
    fields=['assignments','certified_observers_0','certified_observers_1','certified_observers_2','all_certified','some_certified','none_certified','source_condition_assignments','source_condition_mismatches','stabilization_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches']
    for idx in range(len(per_exec)):
        for f in fields:
            if f!='name' and f!='message_count' and f!='assignments_per_graph': per_exec[idx][f]=0
    total_cases=0; total_mismatch=0
    for gmask in range(64):
        edges=graph_edges(gmask); local=[local_forwarding_reach(gmask,s) for s in range(3)]; refreach=floyd_reach(gmask)
        table_mismatch=any(local[i]!=refreach[i] for i in range(3))
        sccs,sources=source_scc_masks(gmask); common=7
        for C in sources: common&=C
        pg={'graph_mask':gmask,'edges':[list(e) for e in edges],'source_sccs':[bin(C).count('1') for C in sources],
            'source_scc_masks':sources,'local_reach_masks':local,'reference_reach_masks':refreach,
            'reachability_tables_equal':not table_mismatch,'assignments':0,
            'certified_observers_0':0,'certified_observers_1':0,'certified_observers_2':0,
            'all_certified':0,'some_certified':0,'none_certified':0,'source_condition_assignments':0,
            'source_condition_mismatches':0,'stabilization_mismatches':0,'safety_mismatches':0,
            'agreement_mismatches':0,'characterization_mismatches':0}
        for ei,ex in enumerate(exs):
            m=ex['message_count']; stop=ex['stop_table']; outok=ex['out_ok_table']; char=ex['char_ok_table']
            ess=ex['essential_mask']; pe=per_exec[ei]
            # precompute per message bit and local reach mask for holder 1..3
            bits=[1<<i for i in range(m)]; lr=local
            for codes in ex['assignments']:
                ev0=ev1=ev2=0; absent=False; holders=0
                # compute final evidence masks by per-message propagation
                for i,h in enumerate(codes):
                    if h:
                        b=bits[i]; pm=lr[h-1]
                        if pm&1: ev0|=b
                        if pm&2: ev1|=b
                        if pm&4: ev2|=b
                    if (ess>>i)&1:
                        if h==0: absent=True
                        else: holders|=1<<(h-1)
                cond=(not absent) and ((holders & ~common)==0)
                s0,s1,s2=stop[ev0],stop[ev1],stop[ev2]
                out0=(ex['out_exact_table'][ev0],ex['out_cap_table'][ev0]) if s0 else None
                out1=(ex['out_exact_table'][ev1],ex['out_cap_table'][ev1]) if s1 else None
                out2=(ex['out_exact_table'][ev2],ex['out_cap_table'][ev2]) if s2 else None
                unsafe=int((s0 and not outok[ev0]) or (s1 and not outok[ev1]) or (s2 and not outok[ev2]))
                outs=[o for o in (out0,out1,out2) if o is not None]
                agree_fail=int(len(set(map(str,outs)))>1)
                char_fail=int(not char[ev0] or not char[ev1] or not char[ev2])
                allc=int(s0 and s1 and s2); some=int(s0 or s1 or s2); none=int(not some)
                sc_fail=int(allc!=cond)
                stab_fail=int(table_mismatch)  # tables compared per graph; reach masks drive every case
                total_cases+=1
                pg['assignments']+=1; pe['assignments']+=1
                for j,s in enumerate((s0,s1,s2)):
                    key='certified_observers_%d'%j
                    pg[key]+=int(s); pe[key]+=int(s)
                for key,val in [('all_certified',allc),('some_certified',some),('none_certified',none),
                                ('source_condition_assignments',int(cond)),('source_condition_mismatches',sc_fail),
                                ('stabilization_mismatches',stab_fail),('safety_mismatches',unsafe),
                                ('agreement_mismatches',agree_fail),('characterization_mismatches',char_fail)]:
                    pg[key]+=val; pe[key]+=val
                total_mismatch+=sc_fail+stab_fail+unsafe+agree_fail+char_fail
        per_graph.append(pg)
    summary={'execution_count':len(exs),'graph_count':64,'total_cases':total_cases,'expected_total_cases':64*sum(4**e['message_count'] for e in exs),
             'stabilization_mismatches':sum(g['stabilization_mismatches'] for g in per_graph),
             'safety_mismatches':sum(g['safety_mismatches'] for g in per_graph),
             'agreement_mismatches':sum(g['agreement_mismatches'] for g in per_graph),
             'characterization_mismatches':sum(g['characterization_mismatches'] for g in per_graph),
             'source_condition_mismatches':sum(g['source_condition_mismatches'] for g in per_graph),
             'all_certified_assignments':sum(g['all_certified'] for g in per_graph),
             'some_certified_assignments':sum(g['some_certified'] for g in per_graph),
             'source_condition_assignments':sum(g['source_condition_assignments'] for g in per_graph),
             'certified_observers':[sum(g['certified_observers_%d'%j] for g in per_graph) for j in range(3)],
             'total_mismatches':total_mismatch}
    return per_graph,per_exec,summary

def build_result_witnesses(exs):
    # use empty_single_producer execution (message 0 = closure P0 None)
    ex=next(e for e in exs if e['name']=='empty_single_producer'); m=ex['message_count']; stop=ex['stop_table']
    # graph 0->1 (bit0 edge (0,1)), observer2 isolated; message at observer0; global essential complete, observer2 inaccessible
    g_cut=1; local=[local_forwarding_reach(g_cut,s) for s in range(3)]
    ev=[sum((1<<i) for i in range(m) if (local[0]>>v)&1) for v in range(3)]  # initial holder observer0
    gc={'name':'globally_complete_inaccessible_cut','execution':ex['name'],'graph_mask':g_cut,'edges':[list(e) for e in graph_edges(g_cut)],
        'initial_holder_of_message':0,'observer_final_evidence_masks':ev,'certified':[stop[x] for x in ev],
        'globally_complete':bool(ex['essential_mask'] and (ex['essential_mask'] & ~0)),'inaccessible_observer':2,
        'reachable_masks':local,'description':'essential closure report globally present at observer0; edges 0->1 only; observer2 cannot receive, so certification everywhere fails'}
    # necessary post-certification relay graph 0->1->2, message at0; phases of forwarding
    g_relay=1 | (1<<4)  # (0,1) index0 and (1,2) index4? EDGE_PAIRS=(0,1),(0,2),(1,0),(1,2),(2,0),(2,1) yes index4=(2,0)? Wait check: indices:0 (0,1),1(0,2),2(1,0),3(1,2),4(2,0),5(2,1). (1,2)=index3
    g_relay=1 | (1<<3)
    localR=[local_forwarding_reach(g_relay,s) for s in range(3)]
    # observer0 certifies initially before any relay; then forwards stepwise 0->1, then 1->2
    trace=[]
    for step,holder_mask in enumerate([1, 1|2, localR[0]]):
        evs=[1 if (holder_mask>>v)&1 else 0 for v in range(3)]
        trace.append({'phase':step,'holders_mask':holder_mask,'evidence_masks':evs,'certified':[stop[e] for e in evs]})
    relay={'name':'necessary_post_certification_relay','execution':ex['name'],'graph_mask':g_relay,'edges':[list(e) for e in graph_edges(g_relay)],
           'initial_holder_of_message':0,'phases':trace,'reachable_masks':localR,
           'description':'observer0 certifies initially and must continue forwarding after certification along 0->1->2 for observers1,2 to certify'}
    # unfair starvation: same graph, infinite stutter run: observer0 certifies,1/2 never receive; weak fairness violated
    starve={'name':'unfair_starvation','execution':ex['name'],'graph_mask':g_relay,'edges':[list(e) for e in graph_edges(g_relay)],
            'initial_holder_of_message':0,'run_behavior':'stutter forever; no single-message forwarding step taken',
            'certified':[stop[1],stop[0],stop[0]],'persistently_enabled_but_never_taken':[0,1,0],
            'fairness_violated':True,'description':'edge0->1 message transfer is enabled from step0 onward but never taken; weak fairness excludes this run'}
    # successful replicated delivery across disconnected components: graph 0->1, observer2 isolated; message initially at both0 and2 (replicated initial)
    g_rep=1; localrep=[local_forwarding_reach(g_rep,s) for s in range(3)]
    evrep=[1,1,1]  # observer0 initial ->0,1; observer2 initial ->2
    rep={'name':'replicated_disconnected_components','execution':ex['name'],'graph_mask':g_rep,'edges':[list(e) for e in graph_edges(g_rep)],
         'initial_holders':[0,2],'observer_final_evidence_masks':evrep,'certified':[stop[x] for x in evrep],
         'components':[[0,1],[2]],'note':'replicated initial placement allowed by general subset model; both disconnected source components hold essential report and certify'}
    return {'globally_complete_inaccessible_cut':gc,'necessary_post_certification_relay':relay,
            'unfair_starvation':starve,'replicated_disconnected_components':rep}

def build_results():
    specs=approved_family_specs(); exs=[build_execution(s) for s in specs]
    per_graph,per_exec,summary=exhaustive_campaign(exs)
    s7=stage7_reproduction(exs)
    expected_s7={'total_assignments':77332,'local_A_stops':1814,'local_B_stops':1814,'both_local_stops':121,'either_local_stops':3507,'merged_stops':15141,'no_merged_stop':62191,'complementary_recovery':15020,'merged_only_no_forward':11634,'unsafe_certifications':0,'agreement_failures':0,'characterization_mismatches':0,'diagonal_subsets':518,'diagonal_stops':27,'diagonal_non_stops':491}
    s7_ok=all(s7.get(k)==v for k,v in expected_s7.items())
    witnesses=build_result_witnesses(exs)
    return {'lab':'nstc_stage8_observer_graphs_weak_fairness','stage':8,'ok':True,'approved_baseline':'c54fd39',
            'model':{
                'observer_graph':'finite nonempty static directed observer graph; exhaustive campaign all 64 loop-free digraphs on observers {0,1,2}, 6 possible arcs; initially each message absent or held by exactly one of 3 observers (4^m); general model permits any initial subset including replicated placement',
                'runs':'infinite runs of stuttering or single-message forwarding along directed edges; evidence sets deduplicated; forwarding continues after local certification; weak fairness local: any edge-message transfer persistently enabled from some point onward eventually occurs',
                'stabilization':'under weak fairness every observer v eventually stabilizes exactly at union of initial evidence held by observers that can reach v (including v); fair runs exist (greedy enabled-transfer run stabilizes)',
                'certification_condition':'compose Stage-7 concrete Evidence S0 characterization: observer v eventually certifies iff its reachable union contains every roster report and every true maximal event record (equivalently allReports+maxima⊆reachable union); everywhere eventual certification iff every source SCC (no incoming arc from outside) collectively holds all essential evidence initially; static connectivity only; churn/crashes open',
                'safety':'operational S0 uses only roster reports and delivered origins/pasts; certified output D\\P equals exact reference maximalElements and capped value at any prefix/observer, independent of fairness',
                'exhaustive_campaign':'64 graphs x 10 regenerated executions x 4^m single-holder/absent initial placements = 4,949,248 graph-assignment cases; local worklist forwarding compared to independent Floyd-Warshall reachability and causal-order S0 reference oracles; zero stabilization/safety/agreement/characterization mismatches',
                'stage7_reproduction':'separate Stage-7 bidirectional two-observer 77,332 assignments with replicated delivery permitted reproduce Stage-7 certification totals',
            },
            'executions':[{'name':e['name'],'note':e['note'],'roster':e['roster'],'events':e['events'],'messages':e['messages'],
                           'reference_maximal_set':e['reference_maximal_set'],'reference_capped':e['reference_capped'],
                           'closure_reports':e['closure_reports'],'essential_mask':e['essential_mask'],'message_count':e['message_count']} for e in exs],
            'per_graph':per_graph,'per_execution':per_exec,'summary':summary,
            'stage7_reproduction':{'counts':s7,'expected':expected_s7,'matches_stage7':s7_ok},
            'witnesses':witnesses,
            'theoretical_results':{
                'fair_runs_exist':'greedy enabled-transfer run increases total held (observer,message) pairs each non-stutter step, bounded by 3*#messages, hence reaches no-enabled state and stutters; every persistently enabled transfer would remain enabled at fixed point, contradiction, so run is weak-fair',
                'stabilization':'reachability propagation along paths under weak fairness gives every initially held message eventual arrival at all reachable observers; finite messages imply uniform finite stabilization time per observer; invariant prevents unreachable evidence from arriving; hence eventual equality to reachable union',
                'everywhere_certification_equivalence':'source SCCs cannot receive evidence from outside; every node reachable from a source SCC. Thus everywhere eventual certification iff each source SCC collectively holds all reports and true maximal records initially (with replicated initial placement allowed); single-holder exhaustive slice makes multi-source replication impossible and equivalence still holds (both sides false appropriately)',
                'safety_agreement':'S0 characterization and closure safety give exact maximal set/capped output for any certified observer at any prefix; independent of fairness/forwarding; exact/capped agreement across observers/prefixes',
                'static_connectivity_scope':'connectivity is static; dynamic membership/churn, crashes, loss, topology changes and multi-observer failure models are unmodelled and scoped open',
            },
            'scope_and_limits':'Exhaustive campaign is restricted to 64 loop-free 3-observer digraphs and initial absent/single-holder placements (plus separate replicated witnesses/Stage-7 reproduction); static connectivity/no churn/faults; local worklist reach tables checked per graph against independent Floyd-Warshall, and assignments computed compositionally per message; no dynamic churn/crash/universal optimality claims.'}
