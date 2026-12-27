"""Independent verifier for Stage-5 online closure lab."""
from __future__ import annotations
from itertools import permutations
from collections import Counter
import copy, json
MAX_CAP=2
def _ceil_log2(n):
    if n<=1: return 0
    b=0; x=1
    while x<n: x<<=1; b+=1
    return b
def _validate(entry):
    roster=entry['roster']; events=entry['events']
    origins=[e['origin'] for e in events]; past={e['origin']:set(e['past']) for e in events}
    by={p:[] for p in roster}
    for e in events: by[e['producer']].append(e)
    for p in roster: by[p].sort(key=lambda x:x['seq'])
    ok=True
    for p,es in by.items():
        if [e['seq'] for e in es]!=list(range(1,len(es)+1)): ok=False
        for i,a in enumerate(es):
            for b in es[i+1:]:
                if a['origin'] not in past[b['origin']]: ok=False
    for y,ps in past.items():
        for x in ps:
            if y in past[x] or not past[x].issubset(ps): ok=False
    allp=set().union(*past.values()) if past else set()
    mx=sorted(o for o in origins if o not in allp)
    reports={p:(by[p][-1]['origin'] if by[p] else None) for p in roster}
    return {'ok':ok,'origins':origins,'past':past,'roster':roster,'reference':mx,'capped':min(MAX_CAP,len(mx)),'reports':reports}
def _step(st,msg):
    r=dict(st['r']); c=dict(st['c'])
    if msg['kind']=='record': r[msg['origin']]=tuple(msg['past'])
    else: c[msg['producer']]=msg['final']
    return {'r':r,'c':c}
def _decide(st,roster):
    D=set(st['r']); P=set()
    for ps in st['r'].values(): P.update(ps)
    allrep=all(p in st['c'] for p in roster)
    finals=[f for p in roster if p in st['c'] for f in [st['c'][p]] if f is not None]
    cond=allrep and all(f in D or f in P for f in finals)
    if not cond: return {'stop':False,'cond':False,'exact':None,'cap':None}
    mx=sorted(f for f in finals if f in D and f not in P)
    return {'stop':True,'cond':True,'exact':mx,'cap':min(MAX_CAP,len(mx))}
def _resources(entry,valid):
    events=entry['events']; roster=entry['roster']; K=len(roster); R=len(events)
    max_ep=max([max([e['seq'] for e in events if e['producer']==p],default=0) for p in roster] or [0])
    pid=_ceil_log2(K) if K>1 else 0; oid=pid+_ceil_log2(max_ep+1)
    roster_init=K*pid+_ceil_log2(K+1)+1
    report=pid+1+oid; closure_comm=K*report
    prod_state=K*(1+oid); mon_table=K*(1+oid)
    readout_exact=len(valid['reference'])*oid+_ceil_log2(K+1); readout_cap=2
    total=roster_init+closure_comm+prod_state+mon_table+readout_exact
    rec_bits=oid+R; lp=_ceil_log2(R+1); comm=R*lp+R*rec_bits; mem=R*rec_bits+R
    init=K*_ceil_log2(K+1)+R+1; wait_total=init+comm+mem+readout_exact
    return {'K':K,'R':R,'max_ep':max_ep,'pid':pid,'oid':oid,'roster_init':roster_init,'report':report,
            'closure_comm':closure_comm,'prod_state':prod_state,'mon_table':mon_table,
            'readout_exact':readout_exact,'readout_cap':readout_cap,'total':total,
            'wait_total':wait_total,'delta':total-wait_total}
def independent_reference(pkg):
    out={}
    for e in pkg['adversarial_family']['executions']:
        v=_validate(e); msgs=e['messages']; M=len(msgs); roster=e['roster']
        perms=list(permutations(range(M))); stop_fail=0; safefail=0; outputs=set(); delays=[]; cfirst=0; srec=Counter(); ccounts=set(); cfirst_ex=None
        for pi,perm in enumerate(perms):
            cp=[i+1 for i,mi in enumerate(perm) if msgs[mi]['kind']=='closure']
            rp=[i+1 for i,mi in enumerate(perm) if msgs[mi]['kind']=='record']
            if cp and rp and max(cp)<min(rp):
                cfirst+=1
                if cfirst_ex is None: cfirst_ex=[msgs[i] for i in perm]
            st={'r':{},'c':{}}; first=None; first_len=None
            for idx,mi in enumerate(perm,1):
                st=_step(st,msgs[mi]); d=_decide(st,roster)
                if d['stop']:
                    if first is None: first=(d['exact'],d['cap']); first_len=idx
                    if d['exact']!=v['reference'] or d['cap']!=v['capped']: safefail+=1
            if first is None: stop_fail+=1
            else:
                outputs.add(json.dumps([first[0],first[1]])); ar=rp[-1] if rp else 0
                delays.append(ar-first_len); srec[sum(1 for mi in perm[:first_len] if msgs[mi]['kind']=='record')]+=1
                ccounts.add(sum(1 for mi in perm[:first_len] if msgs[mi]['kind']=='closure'))
        res=_resources(e,v)
        out[e['name']]={'valid':v,'perms':len(perms),'stop_fail':stop_fail,'safety_fail':safefail,'outputs':sorted(outputs),
                        'delays':delays,'cfirst':cfirst,'cfirst_ex':cfirst_ex,'srec':srec,'ccounts':sorted(ccounts),'res':res}
    return out
def verify_package(pkg):
    errs=[]; refs=independent_reference(pkg)
    if pkg.get('ok') is not True or pkg.get('stage')!=5: errs.append('header')
    ents=pkg['adversarial_family']['executions']
    if pkg['adversarial_family']['execution_count']!=len(ents) or len(ents)!=10: errs.append('family_count')
    for e in ents:
        n=e['name']; r=refs[n]; v=r['valid']
        if not v['ok']: errs.append('invalid:'+n)
        if e.get('reference_maximal_set')!=v['reference'] or e.get('reference_capped')!=v['capped']: errs.append('ref:'+n)
        if e.get('closure_reports')!=v['reports']: errs.append('reports:'+n)
        if e.get('permutation_count')!=r['perms'] or e.get('all_fair_schedules_stop')!=(r['stop_fail']==0) or r['stop_fail']!=0: errs.append('liveness:'+n)
        if e.get('safety_failures')!=r['safety_fail'] or r['safety_fail']!=0 or e.get('all_stop_outputs_correct') is not True: errs.append('safety:'+n)
        if e.get('all_stop_outputs')!=r['outputs']: errs.append('outputs:'+n)
        if e.get('closure_before_data_schedule_count')!=r['cfirst']: errs.append('cfirst:'+n)
        if e.get('stop_records_delivered_histogram')!={str(k):v for k,v in sorted(r['srec'].items())}: errs.append('stop_hist:'+n)
        if e.get('stop_closure_reports_at_stop')!=r['ccounts']: errs.append('stop_closures:'+n)
        dl=e.get('delay_vs_wait_all_records',{})
        if dl.get('min')!=min(r['delays']) or dl.get('max')!=max(r['delays']) or dl.get('sum')!=sum(r['delays']): errs.append('delay:'+n)
        if dl.get('histogram')!={str(k):v for k,v in sorted(Counter(r['delays']).items())}: errs.append('delay_hist:'+n)
        if dl.get('positive_early_stop_schedules')+dl.get('zero_schedules')+dl.get('negative_late_stop_schedules')!=r['perms']: errs.append('delay_counts:'+n)
        if dl.get('positive_early_stop_schedules')!=sum(1 for x in r['delays'] if x>0) or dl.get('zero_schedules')!=sum(1 for x in r['delays'] if x==0) or dl.get('negative_late_stop_schedules')!=sum(1 for x in r['delays'] if x<0): errs.append('delay_breakdown:'+n)
        cl=e.get('cost_ledger',{}); rr=r['res']
        pairs=[('K',rr['K']),('R',rr['R']),('max_events_per_producer',rr['max_ep']),('producer_id_bits',rr['pid']),('origin_id_bits',rr['oid']),('roster_initialization_bits',rr['roster_init']),('closure_report_bits_each',rr['report']),('closure_communication_messages',rr['K']),('closure_communication_bits',rr['closure_comm']),('producer_closure_state_bits',rr['prod_state']),('monitor_closure_table_bits',rr['mon_table']),('synchronization_bits',0),('readout_exact_bits',rr['readout_exact']),('readout_capped_bits',rr['readout_cap']),('total_closure_protocol_bits',rr['total']),('baseline_wait_all_records_bits',rr['wait_total']),('delta_closure_minus_wait_all_bits',rr['delta'])]
        for k,val in pairs:
            if cl.get(k)!=val: errs.append('cost:'+n+':'+k)
    imp=pkg['record_only_impossibility']
    ents_by={e['name']:e for e in ents}
    if imp.get('execution_A')!='fork_two_with_empty_third' or imp.get('execution_B')!='fork_two_extend_p2': errs.append('imp_names')
    A=refs.get(imp.get('execution_A','')); B=refs.get(imp.get('execution_B',''))
    if A is None or B is None: errs.append('imp_missing')
    else:
        if ents_by[imp['execution_A']].get('roster')!=ents_by[imp['execution_B']].get('roster'): errs.append('imp_roster_diff')
        if imp.get('same_known_roster') is not True or imp.get('A_roster')!=ents_by[imp['execution_A']].get('roster') or imp.get('B_roster')!=ents_by[imp['execution_B']].get('roster'): errs.append('imp_roster')
        # independently rebuild record-only prefix states from raw record messages and same roster
        pre=[m for m in ents_by[imp['execution_A']]['messages'] if m['kind']=='record']
        if imp.get('common_record_only_prefix')!=pre: errs.append('imp_prefix')
        def _rec_state(msgs):
            st={}
            for m in msgs:
                if m['kind']=='record': st[m['origin']]=tuple(m['past'])
            return st
        stA=_rec_state(pre); stB=_rec_state([m for m in ents_by[imp['execution_B']]['messages'] if m['kind']=='record'][:len(pre)])
        same=(ents_by[imp['execution_A']]['roster']==ents_by[imp['execution_B']]['roster'] and stA==stB)
        if imp.get('record_only_state_equal')!=same or not same: errs.append('imp_state')
        if imp.get('A_reference_maximal_set')!=A['valid']['reference'] or imp.get('B_reference_maximal_set')!=B['valid']['reference']: errs.append('imp_ref')
        if imp.get('A_delivered_capped')!=A['valid']['capped'] or imp.get('B_delivered_capped')!=B['valid']['capped']: errs.append('imp_cap')
        if not imp.get('fair_extension_exists'): errs.append('imp_extend')
        if A['valid']['reference']==B['valid']['reference'] or A['valid']['capped']==B['valid']['capped']: errs.append('imp_diff')
        if not imp.get('theorem') or not imp.get('full_causal_replay'): errs.append('imp_text')
    mask=pkg['capped_insufficiency']
    fm=refs['fork_three_capmask']['valid']
    # independently simulate reported masking prefix raw messages
    st={'r':{},'c':{}}
    for m in mask.get('prefix_messages',[]):
        if m.get('kind')=='record': st['r'][m.get('origin')]=tuple(m.get('past',[]))
        elif m.get('kind')=='closure': st['c'][m.get('producer')]=m.get('final')
        else: errs.append('mask_msg_kind')
    md=_decide(st,ents_by['fork_three_capmask']['roster'])
    if (mask.get('stop_condition_holds')!=md['cond'] or mask.get('reference_exact')!=fm['reference'] or mask.get('exact_recovered')!=(md['exact'] if md['exact'] is not None else sorted(f for f in (st['c'].values()) if f is not None and f in st['r'] and not any(f in ps for ps in st['r'].values()))) or mask.get('capped_equality_holds')!=((md['cap'] if md['stop'] else min(2,len([f for f in st['c'].values() if f is not None and f in st['r'] and not any(f in ps for ps in st['r'].values())])))==fm['capped']) or mask.get('exact_equality_holds')!=(sorted([f for f in st['c'].values() if f is not None and f in st['r'] and not any(f in ps for ps in st['r'].values())])==fm['reference'])):
        errs.append('masking')
    sm=pkg['summary']
    exp_perm=sum(r['perms'] for r in refs.values()); exp_cf=sum(r['cfirst'] for r in refs.values())
    if sm.get('execution_count')!=10 or sm.get('permutations_checked')!=exp_perm or sm.get('all_fair_schedules_stop') is not True or sm.get('all_safety_clear') is not True or sm.get('all_stop_outputs_correct') is not True or sm.get('closure_before_data_total_schedules')!=exp_cf: errs.append('summary_stop')
    if sm.get('total_closure_bits')!=sum(r['res']['total'] for r in refs.values()) or sm.get('total_wait_all_bits')!=sum(r['res']['wait_total'] for r in refs.values()) or sm.get('total_delta_bits')!=sum(r['res']['delta'] for r in refs.values()): errs.append('summary_costs')
    if sm.get('total_delay_sum')!=sum(sum(r['delays']) for r in refs.values()): errs.append('summary_delay')
    return not errs, {'errors':errs}
def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'reason':info.get('errors',[])[:2]})
    def ent(n): return lambda p: next(e for e in p['adversarial_family']['executions'] if e['name']==n)
    add('header',lambda p:p.__setitem__('ok',False))
    add('family_count',lambda p:p['adversarial_family'].__setitem__('execution_count',9))
    add('ref_set',lambda p:ent('fork_three_capmask')(p)['reference_maximal_set'].pop())
    add('ref_cap',lambda p:ent('fork_three_capmask')(p).__setitem__('reference_capped',1))
    add('reports',lambda p:ent('chain_with_empty_producer')(p)['closure_reports'].__setitem__('P1','P0#1'))
    add('perm_count',lambda p:ent('fork_two_complete')(p).__setitem__('permutation_count',23))
    add('all_stop',lambda p:ent('diamond_four_producers')(p).__setitem__('all_fair_schedules_stop',False))
    add('safety_fail',lambda p:ent('fork_two_extend_p2')(p).__setitem__('safety_failures',1))
    add('outputs',lambda p:ent('single_chain_four')(p).__setitem__('all_stop_outputs',[]))
    add('cfirst',lambda p:ent('cross_chain_two_producers')(p).__setitem__('closure_before_data_schedule_count',0))
    add('stop_hist',lambda p:ent('fork_three_capmask')(p).__setitem__('stop_records_delivered_histogram',{'0':1}))
    add('stop_closures',lambda p:ent('fork_two_with_empty_third')(p).__setitem__('stop_closure_reports_at_stop',[1]))
    add('delay_min',lambda p:ent('diamond_four_producers')(p)['delay_vs_wait_all_records'].__setitem__('min',99))
    add('delay_hist',lambda p:ent('chain_with_empty_producer')(p)['delay_vs_wait_all_records'].__setitem__('histogram',{}))
    add('delay_breakdown',lambda p:ent('fork_two_complete')(p)['delay_vs_wait_all_records'].__setitem__('zero_schedules',99))
    add('cost_total',lambda p:ent('diamond_four_producers')(p)['cost_ledger'].__setitem__('total_closure_protocol_bits',0))
    add('cost_wait',lambda p:ent('single_chain_four')(p)['cost_ledger'].__setitem__('baseline_wait_all_records_bits',0))
    add('cost_delta',lambda p:ent('fork_three_capmask')(p)['cost_ledger'].__setitem__('delta_closure_minus_wait_all_bits',0))
    add('imp_state',lambda p:p['record_only_impossibility'].__setitem__('record_only_state_equal',False))
    add('imp_cap',lambda p:p['record_only_impossibility'].__setitem__('A_delivered_capped',1))
    add('masking_stop',lambda p:p['capped_insufficiency'].__setitem__('stop_condition_holds',True))
    add('masking_exact',lambda p:p['capped_insufficiency'].__setitem__('exact_recovered',['P0#1','P1#1','P2#1']))
    add('masking_cap',lambda p:p['capped_insufficiency'].__setitem__('capped_equality_holds',False))
    add('summary_cf',lambda p:p['summary'].__setitem__('closure_before_data_total_schedules',0))
    return {'count':len(tests),'all_rejected':all(t['rejected'] for t in tests),'tests':tests}
