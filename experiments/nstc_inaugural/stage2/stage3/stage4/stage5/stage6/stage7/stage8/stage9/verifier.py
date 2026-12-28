"""Independent verifier for Stage-9 replicated initial placements and forwarding cost bounds."""
from __future__ import annotations
from itertools import product
import copy, json
MAX_CAP=2; EDGES=[(0,1),(0,2),(1,0),(1,2),(2,0),(2,1)]
PINNED=[
 {'name':'empty_single_producer','roster':['P0'],'events':[]},
 {'name':'empty_all_two_producers','roster':['P0','P1'],'events':[]},
 {'name':'chain_with_empty_producer','roster':['P0','P1'],'events':[{'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P0#2','producer':'P0','seq':2,'past':['P0#1']}]},
 {'name':'fork_two_with_empty_third','roster':['P0','P1','P2'],'events':[{'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]}]},
]
def _ceil_log2(n):
    if n<=1: return 0
    b=0; x=1
    while x<n: x<<=1; b+=1
    return b
def _build(spec):
    roster=list(spec['roster']); events=[{'origin':e['origin'],'producer':e['producer'],'seq':int(e['seq']),'past':list(e['past'])} for e in spec['events']]
    origins=[e['origin'] for e in events]; past={e['origin']:set(e['past']) for e in events}
    ok=len(set(roster))==len(roster) and len(set(origins))==len(origins)
    by={p:[] for p in roster}
    for e in events:
        if e['producer'] not in by or e['origin'] in e['past'] or any(x not in origins for x in e['past']): ok=False
        else: by[e['producer']].append(e)
    for p,es in by.items():
        es.sort(key=lambda x:x['seq'])
        if [e['seq'] for e in es]!=list(range(1,len(es)+1)): ok=False
        for i,a in enumerate(es):
            for b in es[i+1:]:
                if a['origin'] not in past[b['origin']]: ok=False
    for y,ps in past.items():
        for x in ps:
            if y in past[x] or not past[x].issubset(ps): ok=False
    allp=set().union(*past.values()) if past else set(); mx=sorted(o for o in origins if o not in allp)
    reps={p:(by[p][-1]['origin'] if by[p] else None) for p in roster}
    msgs=[{'kind':'record','origin':e['origin'],'past':sorted(e['past'])} for e in events]
    msgs += [{'kind':'closure','producer':p,'final':reps[p]} for p in roster]
    m=len(msgs); rep_idx=[i for i,x in enumerate(msgs) if x['kind']=='closure']; max_idx=[i for i,x in enumerate(msgs) if x['kind']=='record' and x['origin'] in mx]
    ess=sum(1<<i for i in rep_idx+max_idx)
    K=len(roster); max_ep=max([e['seq'] for e in events] or [0]); pid=_ceil_log2(K) if K>1 else 0; oid=pid+_ceil_log2(max_ep+1); hdr=2*_ceil_log2(3)
    weights=[]
    for x in msgs:
        if x['kind']=='record': payload=1+oid+len(x['past'])*oid
        else: payload=1+pid+1+oid
        weights.append(hdr+payload)
    stop=[False]*(1<<m); out=[None]*(1<<m); cap=[None]*(1<<m); outok=[True]*(1<<m); char=[True]*(1<<m)
    for mask in range(1<<m):
        rec={}; rep={}
        for i,x in enumerate(msgs):
            if not (mask>>i)&1: continue
            if x['kind']=='record': rec[x['origin']]=set(x['past'])
            else: rep[x['producer']]=x['final']
        D=set(rec); P=set().union(*rec.values()) if rec else set(); allrep=all(p in rep for p in roster)
        finals=[f for p in roster if p in rep for f in [rep[p]] if f is not None]
        cond=allrep and all(f in D or f in P for f in finals); stop[mask]=cond
        if cond:
            ex=sorted(D-P); out[mask]=ex; cap[mask]=min(MAX_CAP,len(ex)); outok[mask]=(ex==mx and cap[mask]==min(MAX_CAP,len(mx)))
        char[mask]=(cond==(all((mask>>i)&1 for i in rep_idx) and all((mask>>i)&1 for i in max_idx)))
    return {'ok':ok,'mx':mx,'cap':min(MAX_CAP,len(mx)),'reps':reps,'msgs':msgs,'m':m,'ess':ess,'weights':weights,'stop':stop,'out':out,'cap_tab':cap,'outok':outok,'char':char,'assignments':list(product(range(8),repeat=m))}
def _wl(mask,src):
    h=1<<src; changed=True
    while changed:
        changed=False
        for i,(u,v) in enumerate(EDGES):
            if (mask>>i)&1 and ((h>>u)&1) and not ((h>>v)&1): h|=1<<v; changed=True
    return h
def _floyd(mask):
    a=[[False]*3 for _ in range(3)]
    for i,(u,v) in enumerate(EDGES):
        if (mask>>i)&1: a[u][v]=True
    for i in range(3): a[i][i]=True
    for k in range(3):
        for i in range(3):
            for j in range(3): a[i][j]=a[i][j] or (a[i][k] and a[k][j])
    return [sum(1<<j for j in range(3) if a[i][j]) for i in range(3)]
def _scc(mask):
    r=[_wl(mask,s) for s in range(3)]; seen=set(); comps=[]
    for u in range(3):
        if u in seen: continue
        C=0
        for v in range(3):
            if (r[u]>>v)&1 and (r[v]>>u)&1: C|=1<<v; seen.add(v)
        comps.append(C)
    src=[]
    for C in comps:
        inc=any(((mask>>i)&1) and not ((C>>u)&1) and ((C>>v)&1) for i,(u,v) in enumerate(EDGES))
        if not inc: src.append(C)
    return comps,src
_REF_CACHE={}
def independent_reference(pkg):
    key=json.dumps([[e['name'],e['roster'],e['events']] for e in pkg['executions']],sort_keys=True)
    if key in _REF_CACHE: return _REF_CACHE[key]
    pins=[(e['name']==p['name'] and e['roster']==p['roster'] and e['events']==p['events']) for e,p in zip(pkg['executions'],PINNED)]
    tabs=[_build(p) for p in PINNED]
    per_graph=[]; per_exec=[{'name':e['name'],'message_count':t['m'],'assignments_per_graph':8**t['m']} for e,t in zip(pkg['executions'],tabs)]
    flds=['assignments','certified_observers_0','certified_observers_1','certified_observers_2','all_certified','some_certified','none_certified','source_condition_assignments','source_condition_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches','stabilization_mismatches','total_transfers','total_forwarding_bits']
    for pe in per_exec:
        for f in flds: pe[f]=0
    total_cases=total_mismatch=0
    for gm in range(64):
        lr=[_wl(gm,s) for s in range(3)]; fr=_floyd(gm); tok=all(lr[i]==fr[i] for i in range(3)); comps,src=_scc(gm)
        fbs=[]
        for msk in range(8):
            f=0
            for h in range(3):
                if (msk>>h)&1: f|=lr[h]
            fbs.append(f)
        pg={'graph_mask':gm,'source_scc_masks':src,'local_reach_masks':lr,'reference_reach_masks':fr,'reachability_tables_equal':tok}
        for f in flds: pg[f]=0
        for ei,t in enumerate(tabs):
            pe=per_exec[ei]; m=t['m']; stop=t['stop']; outok=t['outok']; ch=t['char']; ess=t['ess']; wts=t['weights']
            for ass in t['assignments']:
                ev=[0,0,0]; source_ok=True; transfers=0; fbits=0
                for i,msk in enumerate(ass):
                    fm=fbs[msk]; bits=1<<i
                    if fm&1: ev[0]|=bits
                    if fm&2: ev[1]|=bits
                    if fm&4: ev[2]|=bits
                    add=bin(fm).count('1')-bin(msk).count('1'); transfers+=add; fbits+=add*wts[i]
                    if (ess>>i)&1:
                        for C in src:
                            if (msk & C)==0: source_ok=False
                s0,s1,s2=stop[ev[0]],stop[ev[1]],stop[ev[2]]
                o0=(t['out'][ev[0]],t['cap_tab'][ev[0]]) if s0 else None; o1=(t['out'][ev[1]],t['cap_tab'][ev[1]]) if s1 else None; o2=(t['out'][ev[2]],t['cap_tab'][ev[2]]) if s2 else None
                unsafe=int((s0 and not outok[ev[0]]) or (s1 and not outok[ev[1]]) or (s2 and not outok[ev[2]]))
                outs=[x for x in (o0,o1,o2) if x is not None]; agree=int(len(set(map(str,outs)))>1)
                chfail=int(not ch[ev[0]] or not ch[ev[1]] or not ch[ev[2]]); allc=int(s0 and s1 and s2); some=int(s0 or s1 or s2); none=int(not some); sc=int(allc!=source_ok); stab=int(not tok)
                total_cases+=1
                for target in (pg,pe):
                    target['assignments']+=1; target['total_transfers']+=transfers; target['total_forwarding_bits']+=fbits
                    for j,s in enumerate((s0,s1,s2)): target['certified_observers_%d'%j]+=int(s)
                    for k,val in [('all_certified',allc),('some_certified',some),('none_certified',none),('source_condition_assignments',int(source_ok)),('source_condition_mismatches',sc),('safety_mismatches',unsafe),('agreement_mismatches',agree),('characterization_mismatches',chfail),('stabilization_mismatches',stab)]:
                        target[k]+=val
                total_mismatch+=sc+stab+unsafe+agree+chfail
        per_graph.append(pg)
    summary={'execution_count':4,'graph_count':64,'total_cases':total_cases,'expected_total_cases':64*sum(8**t['m'] for t in tabs),'all_certified_assignments':sum(g['all_certified'] for g in per_graph),'some_certified_assignments':sum(g['some_certified'] for g in per_graph),'source_condition_assignments':sum(g['source_condition_assignments'] for g in per_graph),'certified_observers':[sum(g['certified_observers_%d'%j] for g in per_graph) for j in range(3)],'stabilization_mismatches':sum(g['stabilization_mismatches'] for g in per_graph),'safety_mismatches':sum(g['safety_mismatches'] for g in per_graph),'agreement_mismatches':sum(g['agreement_mismatches'] for g in per_graph),'characterization_mismatches':sum(g['characterization_mismatches'] for g in per_graph),'source_condition_mismatches':sum(g['source_condition_mismatches'] for g in per_graph),'total_mismatches':total_mismatch,'total_transfers':sum(g['total_transfers'] for g in per_graph),'total_forwarding_bits':sum(g['total_forwarding_bits'] for g in per_graph)}
    res={'tabs':tabs,'pins':pins,'per_graph':per_graph,'per_exec':per_exec,'summary':summary}
    _REF_CACHE[key]=res; return res
def verify_package(pkg):
    errs=[]
    if pkg.get('ok') is not True or pkg.get('stage')!=9: errs.append('header')
    ents=pkg.get('executions',[])
    if len(ents)!=4: errs.append('exec_count')
    if len(ents)==4:
        for e,p in zip(ents,PINNED):
            if e.get('name')!=p['name'] or e.get('roster')!=p['roster'] or e.get('events')!=p['events']: errs.append('pinned_input:'+p['name'])
    if errs: return False, {'errors':errs}
    ref=independent_reference(pkg)
    if len(pkg.get('per_graph',[]))!=64: errs.append('per_graph_len')
    if len(pkg.get('per_execution',[]))!=4: errs.append('per_exec_len')
    for i,(g,rg) in enumerate(zip(pkg.get('per_graph',[]),ref['per_graph'])):
        for k in ['graph_mask','assignments','certified_observers_0','certified_observers_1','certified_observers_2','all_certified','some_certified','none_certified','source_condition_assignments','source_condition_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches','stabilization_mismatches','total_transfers','total_forwarding_bits','source_scc_masks','local_reach_masks','reference_reach_masks','reachability_tables_equal']:
            if g.get(k)!=rg.get(k): errs.append('graph:%d:%s'%(i,k))
    for i,(e,re_) in enumerate(zip(pkg.get('per_execution',[]),ref['per_exec'])):
        for k in ['name','message_count','assignments_per_graph','assignments','certified_observers_0','certified_observers_1','certified_observers_2','all_certified','some_certified','none_certified','source_condition_assignments','source_condition_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches','stabilization_mismatches','total_transfers','total_forwarding_bits']:
            if e.get(k)!=re_.get(k): errs.append('exec:%d:%s'%(i,k))
    for k,v in ref['summary'].items():
        if pkg.get('summary',{}).get(k)!=v: errs.append('summary:'+k)
    for e,t in zip(ents,ref['tabs']):
        if e.get('messages')!=t['msgs'] or e.get('message_count')!=t['m'] or e.get('essential_mask')!=t['ess'] or e.get('msg_transfer_bits')!=t['weights']: errs.append('messages:'+e['name'])
        if e.get('reference_maximal_set')!=t['mx'] or e.get('reference_capped')!=t['cap'] or e.get('closure_reports')!=t['reps']: errs.append('ref:'+e['name'])
    w=pkg.get('witnesses',{})
    rep=w.get('replicated_disconnected',{})
    if rep.get('initial_holder_mask')!=5 or rep.get('final_holder_mask')!=7 or rep.get('certified')!=[True,True,True] or rep.get('transfer_count')!=1 or rep.get('source_scc_masks')!=[1,4]: errs.append('witness_rep')
    multi=w.get('multi_source_replicated_vs_single',{})
    if multi.get('replicated_initial_mask')!=7 or multi.get('replicated_all_certify')!=[True,True,True] or multi.get('single_holder_all_certify')!=[True,False,False]: errs.append('witness_multi')
    crash=w.get('crash_stops_relay',{})
    phases=crash.get('phases',[])
    exp_ph=[(1,[True,False,False]),(3,[True,True,False]),(3,[True,True,False])]
    if len(phases)!=3: errs.append('witness_crash_phases')
    else:
        for ph,(hm,cert) in zip(phases,exp_ph):
            if ph.get('holders_mask')!=hm or ph.get('certified')!=cert: errs.append('witness_crash_phase')
    if crash.get('static_reachable_holders')!=7 or crash.get('fairness_violated_after_crash') is not True: errs.append('witness_crash')
    return not errs, {'errors':errs}
def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn,must_contain=None):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); errs=info.get('errors',[])
        good=(not ok) and (must_contain is None or any(must_contain in e for e in errs))
        tests.append({'mutation':name,'rejected':good,'reason':errs[:2]})
    def pg(i): return lambda p:p['per_graph'][i]
    def pe(i): return lambda p:p['per_execution'][i]
    add('header',lambda p:p.__setitem__('ok',False))
    add('exec_name',lambda p:p['executions'][0].__setitem__('name','WRONG'))
    add('summary_cases',lambda p:p['summary'].__setitem__('total_cases',0))
    add('summary_allcert',lambda p:p['summary'].__setitem__('all_certified_assignments',0))
    add('summary_transfers',lambda p:p['summary'].__setitem__('total_transfers',0))
    add('summary_bits',lambda p:p['summary'].__setitem__('total_forwarding_bits',0))
    add('summary_mismatch',lambda p:p['summary'].__setitem__('safety_mismatches',1))
    add('graph_assign',lambda p:pg(0)(p).__setitem__('assignments',0))
    add('graph_transfers',lambda p:pg(5)(p).__setitem__('total_transfers',0))
    add('graph_reach',lambda p:pg(7)(p)['local_reach_masks'].__setitem__(0,0))
    add('exec_assign',lambda p:pe(0)(p).__setitem__('assignments',0))
    add('exec_allcert',lambda p:pe(3)(p).__setitem__('all_certified',0))
    add('exec_bits',lambda p:pe(2)(p).__setitem__('total_forwarding_bits',0))
    add('witness_rep',lambda p:p['witnesses']['replicated_disconnected'].__setitem__('transfer_count',0))
    add('witness_multi',lambda p:p['witnesses']['multi_source_replicated_vs_single'].__setitem__('single_holder_all_certify',[True,True,True]))
    add('witness_crash',lambda p:p['witnesses']['crash_stops_relay'].__setitem__('fairness_violated_after_crash',False))
    add('witness_crash_phase',lambda p:p['witnesses']['crash_stops_relay']['phases'][1].__setitem__('certified',[True,False,False]))
    add('ref_set',lambda p:next(e for e in p['executions'] if e['name']=='fork_two_with_empty_third')['reference_maximal_set'].pop())
    add('essential',lambda p:p['executions'][0].__setitem__('essential_mask',0))
    add('weights',lambda p:p['executions'][2].__setitem__('msg_transfer_bits',[0]))
    add('messages_payload',lambda p:next(m for m in p['executions'][2]['messages'] if m['kind']=='record' and m['origin']=='P0#2').__setitem__('past',[]))
    def subst(p):
        e=p['executions'][0]; donor=p['executions'][1]
        for k in ['roster','events','messages','message_count','essential_mask','msg_transfer_bits','reference_maximal_set','reference_capped','closure_reports']: e[k]=copy.deepcopy(donor[k])
    add('internally_consistent_input_substitution',subst,must_contain='pinned_input')
    add('swap_execs',lambda p:p['executions'].__setitem__(slice(0,2),list(reversed(p['executions'][0:2]))))
    return {'count':len(tests),'all_rejected':all(t['rejected'] for t in tests),'tests':tests}
