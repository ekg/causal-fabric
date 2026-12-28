"""Independent verifier for Stage-8 observer-graph weak-fairness lab."""
from __future__ import annotations
from itertools import product
import copy, json
MAX_CAP=2
EDGES=[(0,1),(0,2),(1,0),(1,2),(2,0),(2,1)]
PINNED=[
 {'name':'empty_single_producer','roster':['P0'],'events':[]},
 {'name':'empty_all_two_producers','roster':['P0','P1'],'events':[]},
 {'name':'chain_with_empty_producer','roster':['P0','P1'],'events':[{'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P0#2','producer':'P0','seq':2,'past':['P0#1']}]},
 {'name':'cross_chain_two_producers','roster':['P0','P1'],'events':[{'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':['P0#1']},{'origin':'P1#2','producer':'P1','seq':2,'past':['P0#1','P1#1']}]},
 {'name':'fork_two_with_empty_third','roster':['P0','P1','P2'],'events':[{'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]}]},
 {'name':'fork_two_complete','roster':['P0','P1'],'events':[{'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]}]},
 {'name':'fork_two_extend_p2','roster':['P0','P1','P2'],'events':[{'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]},{'origin':'P2#1','producer':'P2','seq':1,'past':['P0#1','P1#1']}]},
 {'name':'fork_three_capmask','roster':['P0','P1','P2'],'events':[{'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]},{'origin':'P2#1','producer':'P2','seq':1,'past':[]}]},
 {'name':'single_chain_four','roster':['P0'],'events':[{'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P0#2','producer':'P0','seq':2,'past':['P0#1']},{'origin':'P0#3','producer':'P0','seq':3,'past':['P0#1','P0#2']},{'origin':'P0#4','producer':'P0','seq':4,'past':['P0#1','P0#2','P0#3']}]},
 {'name':'diamond_four_producers','roster':['P0','P1','P2','P3'],'events':[{'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]},{'origin':'P2#1','producer':'P2','seq':1,'past':['P0#1']},{'origin':'P3#1','producer':'P3','seq':1,'past':['P0#1','P1#1']}]},
]
def _origin_table(e):
    roster=e['roster']; events=e['events']; origins=[x['origin'] for x in events]; past={x['origin']:set(x['past']) for x in events}
    ok=len(set(roster))==len(roster) and len(set(origins))==len(origins)
    by={p:[] for p in roster}
    for x in events:
        if x['producer'] not in by or x['origin'] in x['past'] or any(z not in origins for z in x['past']): ok=False
        else: by[x['producer']].append(x)
    for p,es in by.items():
        es.sort(key=lambda z:z['seq'])
        if [z['seq'] for z in es]!=list(range(1,len(es)+1)): ok=False
        for i,a in enumerate(es):
            for b in es[i+1:]:
                if a['origin'] not in past[b['origin']]: ok=False
    for y,ps in past.items():
        for x in ps:
            if y in past[x] or not past[x].issubset(ps): ok=False
    allp=set().union(*past.values()) if past else set(); mx=sorted(o for o in origins if o not in allp)
    reps={p:(by[p][-1]['origin'] if by[p] else None) for p in roster}
    msgs=[]
    for x in events: msgs.append({'kind':'record','origin':x['origin'],'past':sorted(x['past'])})
    for p in roster: msgs.append({'kind':'closure','producer':p,'final':reps[p]})
    m=len(msgs); rep_idx=[i for i,x in enumerate(msgs) if x['kind']=='closure']
    max_idx=[i for i,x in enumerate(msgs) if x['kind']=='record' and x['origin'] in mx]
    ess=0
    for i in rep_idx+max_idx: ess|=1<<i
    stop=[False]*(1<<m); out=[None]*(1<<m); cap=[None]*(1<<m); outok=[True]*(1<<m); char=[True]*(1<<m)
    for mask in range(1<<m):
        rec={}; rep={}
        for i,x in enumerate(msgs):
            if not (mask>>i)&1: continue
            if x['kind']=='record': rec[x['origin']]=set(x['past'])
            else: rep[x['producer']]=x['final']
        D=set(rec); P=set().union(*rec.values()) if rec else set()
        allrep=all(p in rep for p in roster); finals=[f for p in roster if p in rep for f in [rep[p]] if f is not None]
        cond=allrep and all(f in D or f in P for f in finals)
        stop[mask]=cond
        if cond:
            ex=sorted(D-P); out[mask]=ex; cap[mask]=min(MAX_CAP,len(ex)); outok[mask]=ex==mx and cap[mask]==min(MAX_CAP,len(mx))
        char[mask]=(cond==(all((mask>>i)&1 for i in rep_idx) and all((mask>>i)&1 for i in max_idx)))
    return {'ok':ok,'mx':mx,'cap':min(MAX_CAP,len(mx)),'reps':reps,'msgs':msgs,'m':m,'ess':ess,'stop':stop,'out':out,'cap_tab':cap,'outok':outok,'char':char,'assignments':list(product(range(4),repeat=m))}
def _wl(mask,src):
    holders=1<<src
    changed=True
    while changed:
        changed=False
        for i,(u,v) in enumerate(EDGES):
            if (mask>>i)&1 and ((holders>>u)&1) and not ((holders>>v)&1): holders|=1<<v; changed=True
    return holders
def _floyd(mask):
    a=[[False]*3 for _ in range(3)]
    for i,(u,v) in enumerate(EDGES):
        if (mask>>i)&1: a[u][v]=True
    for i in range(3): a[i][i]=True
    for k in range(3):
        for i in range(3):
            for j in range(3): a[i][j]=a[i][j] or (a[i][k] and a[k][j])
    return [sum(1<<j for j in range(3) if a[i][j]) for i in range(3)]
def _src_scc(mask):
    r=[_wl(mask,s) for s in range(3)]; seen=set(); comps=[]
    for u in range(3):
        if u in seen: continue
        C=sum(1<<v for v in range(3) if (r[u]>>v)&1 and (r[v]>>u)&1)
        for v in range(3):
            if (C>>v)&1: seen.add(v)
        comps.append(C)
    src=[]
    for C in comps:
        inc=any(((C>>u)&1)==0 and ((C>>v)&1)==1 for u,v in EDGES if True) # placeholder fixed below
        inc=False
        for idx,(u,v) in enumerate(EDGES):
            if (mask>>idx)&1 and not ((C>>u)&1) and ((C>>v)&1): inc=True
        if not inc: src.append(C)
    return comps,src
def _ref_campaign(exraw):
    out={}
    for e in exraw:
        t=_origin_table(e); out[e['name']]=t
    return out
_REF_CACHE={}
def independent_reference(pkg):
    key=json.dumps([[e['name'],e['roster'],e['events']] for e in pkg['executions']],sort_keys=True)
    if key in _REF_CACHE: return _REF_CACHE[key]
    # hardcoded pin validation
    maybe={}
    tables=[]
    for e,pin in zip(pkg['executions'],PINNED):
        maybe[e['name']]={'pin_ok':e['name']==pin['name'] and e['roster']==pin['roster'] and e['events']==pin['events']}
        tables.append(_origin_table(e))
    # campaign independent counts
    per_graph=[]; per_exec=[{'name':e['name'],'message_count':t['m'],'assignments_per_graph':4**t['m'],'assignments':0,'certified_observers_0':0,'certified_observers_1':0,'certified_observers_2':0,'all_certified':0,'some_certified':0,'none_certified':0,'source_condition_assignments':0,'source_condition_mismatches':0,'stabilization_mismatches':0,'safety_mismatches':0,'agreement_mismatches':0,'characterization_mismatches':0} for e,t in zip(pkg['executions'],tables)]
    for gm in range(64):
        lr=[_wl(gm,s) for s in range(3)]; fr=_floyd(gm); table_eq=all(lr[i]==fr[i] for i in range(3)); comps,src=_src_scc(gm)
        common=7
        for C in src: common&=C
        pg={'graph_mask':gm,'assignments':0,'certified_observers_0':0,'certified_observers_1':0,'certified_observers_2':0,'all_certified':0,'some_certified':0,'none_certified':0,'source_condition_assignments':0,'source_condition_mismatches':0,'stabilization_mismatches':0,'safety_mismatches':0,'agreement_mismatches':0,'characterization_mismatches':0,'local_reach_masks':lr,'reference_reach_masks':fr,'reachability_tables_equal':table_eq,'source_scc_masks':src}
        for ei,(e,t) in enumerate(zip(pkg['executions'],tables)):
            pe=per_exec[ei]; stop=t['stop']; outok=t['outok']; ch=t['char']; ess=t['ess']; m=t['m']; bits=[1<<i for i in range(m)]
            for codes in t['assignments']:
                ev0=ev1=ev2=0; absent=False; holders=0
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
                o0=(t['out'][ev0],t['cap_tab'][ev0]) if s0 else None; o1=(t['out'][ev1],t['cap_tab'][ev1]) if s1 else None; o2=(t['out'][ev2],t['cap_tab'][ev2]) if s2 else None
                unsafe=int((s0 and not outok[ev0]) or (s1 and not outok[ev1]) or (s2 and not outok[ev2]))
                outs=[x for x in (o0,o1,o2) if x is not None]; agree=int(len(set(map(str,outs)))>1)
                charfail=int(not ch[ev0] or not ch[ev1] or not ch[ev2]); allc=int(s0 and s1 and s2); some=int(s0 or s1 or s2); none=int(not some)
                scfail=int(allc!=cond); stab=int(not table_eq)
                pg['assignments']+=1; pe['assignments']+=1
                for j,s in enumerate((s0,s1,s2)):
                    pg['certified_observers_%d'%j]+=int(s); pe['certified_observers_%d'%j]+=int(s)
                for k,val in [('all_certified',allc),('some_certified',some),('none_certified',none),('source_condition_assignments',int(cond)),('source_condition_mismatches',scfail),('stabilization_mismatches',stab),('safety_mismatches',unsafe),('agreement_mismatches',agree),('characterization_mismatches',charfail)]:
                    pg[k]+=val; pe[k]+=val
        per_graph.append(pg)
    # Stage7 reproduction independent
    s7={'total_assignments':0,'local_A_stops':0,'local_B_stops':0,'both_local_stops':0,'either_local_stops':0,'merged_stops':0,'no_merged_stop':0,'complementary_recovery':0,'merged_only_no_forward':0,'unsafe_certifications':0,'agreement_failures':0,'characterization_mismatches':0,'diagonal_subsets':0,'diagonal_stops':0,'diagonal_non_stops':0}
    for e,t in zip(pkg['executions'],tables):
        for codes in t['assignments']:
            mA=sum(1<<i for i,c in enumerate(codes) if c in (1,3)); mB=sum(1<<i for i,c in enumerate(codes) if c in (2,3)); mU=sum(1<<i for i,c in enumerate(codes) if c in (1,2,3))
            sa,sb,su=t['stop'][mA],t['stop'][mB],t['stop'][mU]
            s7['total_assignments']+=1
            for mm,s in ((mA,sa),(mB,sb),(mU,su)):
                if s and not t['outok'][mm]: s7['unsafe_certifications']+=1
                if not t['char'][mm]: s7['characterization_mismatches']+=1
            outs=[(t['out'][mm],t['cap_tab'][mm]) for mm,s in ((mA,sa),(mB,sb),(mU,su)) if s]
            if len(set(map(str,outs)))>1: s7['agreement_failures']+=1
            s7['local_A_stops']+=int(sa); s7['local_B_stops']+=int(sb); s7['both_local_stops']+=int(sa and sb); s7['either_local_stops']+=int(sa or sb); s7['merged_stops']+=int(su); s7['no_merged_stop']+=int(not su)
            if su and not (sa and sb): s7['complementary_recovery']+=1
            if su and not sa and not sb: s7['merged_only_no_forward']+=1
            if all(c in (0,3) for c in codes):
                s7['diagonal_subsets']+=1
                if su: s7['diagonal_stops']+=1
                else: s7['diagonal_non_stops']+=1
    summary={'execution_count':10,'graph_count':64,'total_cases':sum(g['assignments'] for g in per_graph),'expected_total_cases':64*sum(4**t['m'] for t in tables),
             'stabilization_mismatches':sum(g['stabilization_mismatches'] for g in per_graph),'safety_mismatches':sum(g['safety_mismatches'] for g in per_graph),'agreement_mismatches':sum(g['agreement_mismatches'] for g in per_graph),'characterization_mismatches':sum(g['characterization_mismatches'] for g in per_graph),'source_condition_mismatches':sum(g['source_condition_mismatches'] for g in per_graph),'all_certified_assignments':sum(g['all_certified'] for g in per_graph),'some_certified_assignments':sum(g['some_certified'] for g in per_graph),'source_condition_assignments':sum(g['source_condition_assignments'] for g in per_graph),'certified_observers':[sum(g['certified_observers_%d'%j] for g in per_graph) for j in range(3)],'total_mismatches':sum(g['total_mismatches'] for g in per_graph) if 'total_mismatches' in per_graph[0] else sum(g['source_condition_mismatches']+g['stabilization_mismatches']+g['safety_mismatches']+g['agreement_mismatches']+g['characterization_mismatches'] for g in per_graph)}
    res={'tables':tables,'pin':maybe,'per_graph':per_graph,'per_exec':per_exec,'summary':summary,'s7':s7}
    _REF_CACHE[key]=res
    return res
def verify_package(pkg):
    errs=[]
    if pkg.get('ok') is not True or pkg.get('stage')!=8: errs.append('header')
    ents=pkg.get('executions',[])
    if len(ents)!=10: errs.append('exec_count')
    # pinned spec/message/ref checks before expensive campaign (also catches input substitution)
    if len(ents)==10:
        if [e['name'] for e in ents]!=[p['name'] for p in PINNED]: errs.append('pinned_names')
        for e,pin in zip(ents,PINNED):
            if e.get('name')!=pin['name'] or e.get('roster')!=pin['roster'] or e.get('events')!=pin['events']: errs.append('pinned_input:'+e.get('name','?')); continue
            t=_origin_table(e)
            if e.get('messages')!=t['msgs'] or e.get('message_count')!=t['m'] or e.get('essential_mask')!=t['ess']: errs.append('messages:'+e['name'])
            if e.get('reference_maximal_set')!=t['mx'] or e.get('reference_capped')!=t['cap'] or e.get('closure_reports')!=t['reps']: errs.append('ref:'+e['name'])
    if errs: return False, {'errors':errs}
    ref=independent_reference(pkg)
    # per graph and per execution compare
    if len(pkg.get('per_graph',[]))!=64: errs.append('per_graph_len')
    for i,(g,rg) in enumerate(zip(pkg.get('per_graph',[]),ref['per_graph'])):
        for k in ['assignments','certified_observers_0','certified_observers_1','certified_observers_2','all_certified','some_certified','none_certified','source_condition_assignments','source_condition_mismatches','stabilization_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches','local_reach_masks','reference_reach_masks','reachability_tables_equal','source_scc_masks']:
            if g.get(k)!=rg.get(k): errs.append('graph:%d:%s'%(i,k))
    for i,(e,re_) in enumerate(zip(pkg.get('per_execution',[]),ref['per_exec'])):
        for k in ['name','message_count','assignments_per_graph','assignments','certified_observers_0','certified_observers_1','certified_observers_2','all_certified','some_certified','none_certified','source_condition_assignments','source_condition_mismatches','stabilization_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches']:
            if e.get(k)!=re_.get(k): errs.append('exec:%d:%s'%(i,k))
    for k,val in ref['summary'].items():
        if pkg.get('summary',{}).get(k)!=val: errs.append('summary:'+k)
    if pkg.get('stage7_reproduction',{}).get('counts')!=ref['s7']: errs.append('stage7_counts')
    exp_s7={'total_assignments':77332,'local_A_stops':1814,'local_B_stops':1814,'both_local_stops':121,'either_local_stops':3507,'merged_stops':15141,'no_merged_stop':62191,'complementary_recovery':15020,'merged_only_no_forward':11634,'unsafe_certifications':0,'agreement_failures':0,'characterization_mismatches':0,'diagonal_subsets':518,'diagonal_stops':27,'diagonal_non_stops':491}
    if ref['s7']!=exp_s7 or pkg.get('stage7_reproduction',{}).get('matches_stage7') is not True: errs.append('stage7_match')
    # witnesses independent checks
    w=pkg.get('witnesses',{}); ex0=next(e for e in pkg['executions'] if e['name']=='empty_single_producer'); t0=next(t for t in ref['tables'] if True)
    # use first table (empty_single)
    t0=ref['tables'][0]; stop=t0['stop']
    gc=w.get('globally_complete_inaccessible_cut',{}); lr=[_wl(gc.get('graph_mask',0),s) for s in range(3)]
    ev=[int((lr[0]>>v)&1) for v in range(3)]
    if gc.get('certified')!=[stop[x] for x in ev] or gc.get('observer_final_evidence_masks')!=ev or gc.get('certified',[None])[-1] is not False: errs.append('witness_cut')
    rel=w.get('necessary_post_certification_relay',{})
    gr=rel.get('graph_mask',0); lr_r=[_wl(gr,s) for s in range(3)]
    if rel.get('reachable_masks')!=lr_r or rel.get('phases',[{}])[0].get('certified')!=[stop[1],stop[0],stop[0]]: errs.append('witness_relay')
    if rel.get('phases',[{}])[-1].get('certified')!=[stop[1],stop[1],stop[1]]: errs.append('witness_relay_end')
    star=w.get('unfair_starvation',{})
    if star.get('fairness_violated') is not True or star.get('certified')!=[stop[1],stop[0],stop[0]]: errs.append('witness_starve')
    rel=w.get('necessary_post_certification_relay',{})
    phases=rel.get('phases',[])
    if len(phases)!=3: errs.append('witness_relay_phases')
    else:
        exp_ph=[([1,0,0],[True,False,False]),([1,1,0],[True,True,False]),([1,1,1],[True,True,True])]
        for ph,(evs,cert) in zip(phases,exp_ph):
            if ph.get('evidence_masks')!=evs or ph.get('certified')!=cert: errs.append('witness_relay_phase')
        if phases[0].get('holders_mask')!=1 or phases[1].get('holders_mask')!=3 or phases[2].get('holders_mask')!=7: errs.append('witness_relay_holders')
    rep=w.get('replicated_disconnected_components',{})
    if rep.get('observer_final_evidence_masks')!=[1,1,1] or rep.get('certified')!=[stop[1],stop[1],stop[1]]: errs.append('witness_rep')
    if rep.get('initial_holders')!=[0,2] or rep.get('graph_mask')!=1: errs.append('witness_rep_topology')
    if w.get('unfair_starvation',{}).get('graph_mask')!=9 or w.get('unfair_starvation',{}).get('persistently_enabled_but_never_taken')!=[0,1,0]: errs.append('witness_starve_topology')
    return not errs, {'errors':errs}
def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn,must_contain=None):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); errlist=info.get('errors',[])
        good=(not ok) and (must_contain is None or any(must_contain in e for e in errlist))
        tests.append({'mutation':name,'rejected':good,'reason':errlist[:2]})
    def pg(i): return lambda p:p['per_graph'][i]
    def pe(i): return lambda p:p['per_execution'][i]
    add('header',lambda p:p.__setitem__('ok',False))
    add('exec_count',lambda p:p['executions'][0].__setitem__('name','WRONG'))
    add('summary_cases',lambda p:p['summary'].__setitem__('total_cases',0))
    add('summary_allcert',lambda p:p['summary'].__setitem__('all_certified_assignments',0))
    add('summary_obs',lambda p:p['summary']['certified_observers'].__setitem__(0,0))
    add('summary_mismatch',lambda p:p['summary'].__setitem__('safety_mismatches',1))
    add('graph_assign',lambda p:pg(0)(p).__setitem__('assignments',0))
    add('graph_allcert',lambda p:pg(63)(p).__setitem__('all_certified',0))
    add('graph_source',lambda p:pg(3)(p).__setitem__('source_condition_mismatches',1))
    add('graph_reach',lambda p:pg(7)(p)['local_reach_masks'].__setitem__(0,0))
    add('graph_scc',lambda p:pg(2)(p)['source_scc_masks'].clear())
    add('exec_assign',lambda p:pe(0)(p).__setitem__('assignments',0))
    add('exec_stop',lambda p:pe(8)(p).__setitem__('certified_observers_0',0))
    add('exec_mismatch',lambda p:pe(9)(p).__setitem__('agreement_mismatches',1))
    add('stage7_count',lambda p:p['stage7_reproduction']['counts'].__setitem__('merged_stops',0))
    add('stage7_flag',lambda p:p['stage7_reproduction'].__setitem__('matches_stage7',False))
    add('witness_cut',lambda p:p['witnesses']['globally_complete_inaccessible_cut'].__setitem__('certified',[True,True,True]))
    add('witness_relay',lambda p:p['witnesses']['necessary_post_certification_relay'].__setitem__('reachable_masks',[0,0,0]))
    add('witness_starve',lambda p:p['witnesses']['unfair_starvation'].__setitem__('fairness_violated',False))
    add('witness_rep',lambda p:p['witnesses']['replicated_disconnected_components'].__setitem__('certified',[False,False,False]))
    add('ref_set',lambda p:next(e for e in p['executions'] if e['name']=='fork_three_capmask')['reference_maximal_set'].pop())
    add('essential_mask',lambda p:p['executions'][0].__setitem__('essential_mask',0))
    add('messages_payload',lambda p:next(m for m in p['executions'][2]['messages'] if m['kind']=='record' and m['origin']=='P0#2').__setitem__('past',[]),must_contain='messages')
    def subst(p):
        # internally consistent input substitution: replace first execution's events/messages with another valid pinned execution while keeping name/reference updated
        e=p['executions'][0]; donor=p['executions'][1]
        e['roster']=copy.deepcopy(donor['roster']); e['events']=copy.deepcopy(donor['events']); e['messages']=copy.deepcopy(donor['messages']); e['message_count']=donor['message_count']; e['essential_mask']=donor['essential_mask']; e['reference_maximal_set']=donor['reference_maximal_set']; e['reference_capped']=donor['reference_capped']; e['closure_reports']=donor['closure_reports']
    add('internally_consistent_input_substitution',subst,must_contain='pinned_input')
    add('approved_exec_swap',lambda p:p['executions'].__setitem__(slice(0,2),list(reversed(p['executions'][0:2]))))
    return {'count':len(tests),'all_rejected':all(t['rejected'] for t in tests),'tests':tests}
