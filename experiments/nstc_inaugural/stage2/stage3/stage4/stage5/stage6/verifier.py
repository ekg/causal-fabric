"""Independent verifier for Stage-6 optimized closure / fault / churn lab."""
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
def _step(st,m):
    r=dict(st['r']); c=dict(st['c'])
    if m['kind']=='record': r[m['origin']]=tuple(m['past'])
    else: c[m['producer']]=m['final']
    return {'r':r,'c':c}
def _dec(msgs,roster):
    st={'r':{},'c':{}}
    for m in msgs: st=_step(st,m)
    D=set(st['r']); P=set()
    for ps in st['r'].values(): P.update(ps)
    reps=st['c']; allrep=all(p in reps for p in roster)
    finals=[f for p in roster if p in reps for f in [reps[p]] if f is not None]
    cond=allrep and all(f in D or f in P for f in finals)
    if not cond: return {'stop':False,'exact':None,'cap':None}
    mx=sorted(f for f in finals if f in D and f not in P)
    return {'stop':True,'exact':mx,'cap':min(MAX_CAP,len(mx))}
def _validate(ex):
    roster=ex['roster']; events=ex['events']; origins=[e['origin'] for e in events]; past={e['origin']:set(e['past']) for e in events}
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
    return {'ok':ok,'reference':mx,'capped':min(MAX_CAP,len(mx)),'reports':reps}
def _v2_cost(entry,valid):
    roster=entry['roster']; events=entry['events']; K=len(roster); R=len(events)
    ns={p:sum(1 for e in events if e['producer']==p) for p in roster}; Bs={p:ns[p] for p in roster}; Bmax=max(Bs.values()) if Bs else 0
    pid=_ceil_log2(K) if K>1 else 0; slot={p:pid+_ceil_log2(Bs[p]+1) for p in roster}
    rep=sum(slot.values()); bound=K*_ceil_log2(Bmax+1); rinit=K*pid+_ceil_log2(K+1)+1+bound
    pstate=K+sum(_ceil_log2(Bs[p]+1) for p in roster); mtable=pstate
    readout=len(valid['reference'])*(pid+_ceil_log2(Bmax+1))+_ceil_log2(K+1)
    total=rinit+rep+pstate+mtable+readout
    lower=sum(_ceil_log2(Bs[p]+1) for p in roster)
    prod=1
    for p in roster: prod*=Bs[p]+1
    # independent Stage5 v1 cost formula
    max_ep=max([max([e['seq'] for e in events if e['producer']==p],default=0) for p in roster] or [0])
    pid5=_ceil_log2(K) if K>1 else 0; oid5=pid5+_ceil_log2(max_ep+1)
    roster5=K*pid5+_ceil_log2(K+1)+1; report5=pid5+1+oid5; comm5=K*report5; ps5=K*(1+oid5); mt5=K*(1+oid5); read5=len(valid['reference'])*oid5+_ceil_log2(K+1)
    v1=roster5+comm5+ps5+mt5+read5
    return {'K':K,'R':R,'ns':ns,'Bs':Bs,'Bmax':Bmax,'pid':pid,'rep':rep,'bound':bound,'rinit':rinit,'pstate':pstate,'mtable':mtable,'readout':readout,'total':total,'lower':lower,'joint':_ceil_log2(prod),'v1':v1,'delta':total-v1}
def independent_reference(pkg):
    enc={}
    for e in pkg['optimized_encoding']['entries']:
        v=_validate(e); enc[e['name']]={'valid':v,'cost':_v2_cost(e,v)}
    faults={}
    for ex in pkg['fault_campaign']['omission']['entries']:
        roster=ex['roster']; msgs=ex['messages']; M=len(msgs); nstop=0; stops=0; unsafe=0; minimal=[]
        for mask in range(1<<M):
            rem=[msgs[i] for i in range(M) if not (mask>>i)&1]; d=_dec(rem,roster)
            if d['stop']:
                stops+=1
                if d['exact']!=ex['reference_maximal_set'] or d['cap']!=ex['reference_capped']: unsafe+=1
            else:
                nstop+=1
                if mask!=0:
                    all_true=True
                    for i in range(M):
                        if (mask>>i)&1:
                            rem2=[msgs[j] for j in range(M) if not (mask>>j)&1 or j==i]
                            if not _dec(rem2,roster)['stop']: all_true=False; break
                    if all_true: minimal.append([{'kind':msgs[i]['kind'],'origin':msgs[i].get('origin'),'producer':msgs[i].get('producer'),'final':msgs[i].get('final')} for i in range(M) if (mask>>i)&1])
        faults[ex['name']]={'subsets':1<<M,'stop':stops,'nostop':nstop,'unsafe':unsafe,'minimal':minimal}
    return enc,faults

def verify_package(pkg):
    errs=[]; enc,faults=independent_reference(pkg)
    if pkg.get('ok') is not True or pkg.get('stage')!=6: errs.append('header')
    entries=pkg['optimized_encoding']['entries']
    if len(entries)!=10 or pkg['optimized_encoding']['execution_count']!=10: errs.append('enc_count')
    for e in entries:
        n=e['name']; r=enc.get(n)
        if not r or not r['valid']['ok']: errs.append('invalid:'+n); continue
        v=r['valid']; c=r['cost']
        if e.get('reference_maximal_set')!=v['reference'] or e.get('reference_capped')!=v['capped']: errs.append('ref:'+n)
        if e.get('producer_local_counts')!=c['ns'] or e.get('declared_bounds')!=c['Bs'] or e.get('Bmax')!=c['Bmax'] or e.get('producer_id_bits')!=c['pid']: errs.append('bounds:'+n)
        if e.get('independent_slot_report_bits')!=c['rep'] or e.get('independent_slot_payload_lower_bound_bits')!=c['lower'] or e.get('joint_report_vector_lower_bound_bits')!=c['joint']: errs.append('reports:'+n)
        if e.get('bound_table_bits')!=c['bound'] or e.get('roster_initialization_v2_bits')!=c['rinit'] or e.get('producer_state_v2_bits')!=c['pstate'] or e.get('monitor_table_v2_bits')!=c['mtable'] or e.get('readout_exact_bits')!=c['readout']: errs.append('costparts:'+n)
        if e.get('total_closure_v2_bits')!=c['total'] or e.get('stage5_v1_total_bits')!=c['v1'] or e.get('delta_v2_minus_v1_bits')!=c['delta']: errs.append('costs:'+n)
        if e.get('slot_optimal_within_declared_class')!=(c['rep']==c['pid']*c['K']+c['lower']): errs.append('slotopt:'+n)
        if e.get('synchronization_bits')!=0: errs.append('sync:'+n)
    tot=lambda k: sum(c['cost'][k] for c in enc.values())
    es=pkg['optimized_encoding']['summary']; sm=pkg['summary']
    exp_enc={'execution_count':10,'total_v1_bits':tot('v1'),'total_v2_bits':tot('total'),'total_delta_v2_minus_v1_bits':tot('delta'),'total_independent_slot_payload_lower_bound_bits':tot('lower'),'all_slot_optimal_within_declared_class':all(c['cost']['rep']==c['cost']['pid']*c['cost']['K']+c['cost']['lower'] for c in enc.values())}
    for k,val in exp_enc.items():
        if es.get(k)!=val: errs.append('encsum:'+k)
    # omission checks
    for e in pkg['fault_campaign']['omission']['entries']:
        n=e['name']; r=faults[n]
        if e.get('omission_subsets_checked')!=r['subsets'] or e.get('stop_subsets')!=r['stop'] or e.get('no_stop_subsets')!=r['nostop'] or e.get('safety_failures')!=r['unsafe'] or e.get('minimal_liveness_failure_omissions')!=r['minimal']: errs.append('fault:'+n)
    om=pkg['fault_campaign']['omission']
    for k,val in [('execution_count',10),('total_subsets_checked',sum(r['subsets'] for r in faults.values())),('stop_subsets',sum(r['stop'] for r in faults.values())),('no_stop_subsets',sum(r['nostop'] for r in faults.values())),('safety_failures',sum(r['unsafe'] for r in faults.values())),('minimal_liveness_failure_count',sum(len(r['minimal']) for r in faults.values()))]:
        if om.get(k)!=val: errs.append('omsum:'+k)
    if om.get('safety_failures')!=0: errs.append('omission_unsafe')
    # duplication cases independently
    fam={e['name']:e for e in entries}
    dup=pkg['fault_campaign']['duplication_reordering']
    exp_dup_total=0
    for c in dup.get('cases',[]):
        n=c['name']; ex=fam[n]; base=list(ex['messages']); mult=base[:]
        for kind,key in c['duplicated_specs']:
            for m in base:
                if m['kind']==kind and (m.get('origin')==key or m.get('producer')==key): mult.append(dict(m)); break
        M=len(mult); perms=list(permutations(range(M))); fs=0; fsa=0; outs=set()
        for perm in perms:
            d=_dec([mult[i] for i in perm],ex['roster'])
            if not d['stop']: fs+=1
            elif d['exact']!=ex['reference_maximal_set'] or d['cap']!=ex['reference_capped']: fsa+=1
            else: outs.add(json.dumps([d['exact'],d['cap']]))
        exp_dup_total+=len(perms)
        if c.get('original_message_count')!=len(base) or c.get('duplicated_message_count')!=M or c.get('permutations_checked')!=len(perms) or c.get('all_stop')!=(fs==0) or c.get('safety_failures')!=fsa or c.get('outputs')!=sorted(outs): errs.append('dup:'+n)
    if dup.get('case_count')!=len(dup.get('cases',[])) or dup.get('total_permutations')!=exp_dup_total or dup.get('all_stop') is not True or dup.get('all_safe') is not True: errs.append('dupsum')
    # crash/churn independent
    crash=pkg['fault_campaign']['crash_vs_slow']; ex=fam.get(crash.get('execution',''))
    if ex:
        pre=crash.get('delivered_prefix',[]); d=_dec(pre,ex['roster'])
        if crash.get('stop_condition_holds')!=d['stop'] or crash.get('slow_vs_crash_indistinguishable') is not True: errs.append('crash')
    ch=pkg['fault_campaign']['churn_epoch']; old=ch.get('old_epoch_messages',[])
    # old messages should be Stage5 epoch1 messages; reference new epoch expected fields
    if ch.get('old_epoch_reference')!=['P0#1','P1#1'] or ch.get('new_epoch_reference')!=['P0#2','P1#2']: errs.append('churn_refs')
    d=_dec(old,['P0','P1'])
    if ch.get('old_messages_certify_under_new_epoch')!=d['stop'] or ch.get('output_if_uncautious')!=d['exact'] or ch.get('unsafe_same_roster_new_epoch')!=(d['exact']!=ch.get('new_epoch_reference')) or ch.get('epoch_tag_bits_per_report')!=_ceil_log2(2) or ch.get('total_epoch_tag_bits_K2')!=2*_ceil_log2(2): errs.append('churn')
    # summary
    exp_sum={'execution_count':10,'total_v1_bits':exp_enc['total_v1_bits'],'total_v2_bits':exp_enc['total_v2_bits'],'total_delta_v2_minus_v1_bits':exp_enc['total_delta_v2_minus_v1_bits'],'total_independent_slot_payload_lower_bound_bits':exp_enc['total_independent_slot_payload_lower_bound_bits'],'all_slot_optimal_within_declared_class':exp_enc['all_slot_optimal_within_declared_class'],'omission_subsets_checked':om['total_subsets_checked'],'omission_safety_failures':0,'omission_stop_subsets':om['stop_subsets'],'omission_no_stop_subsets':om['no_stop_subsets'],'duplication_permutations':exp_dup_total,'duplication_all_stop':True,'duplication_all_safe':True,'churn_unsafe_without_epoch_tag':True}
    for k,val in exp_sum.items():
        if pkg.get('summary',{}).get(k)!=val: errs.append('summary:'+k)
    return not errs, {'errors':errs}
def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'reason':info.get('errors',[])[:2]})
    def enc(n): return lambda p: next(e for e in p['optimized_encoding']['entries'] if e['name']==n)
    def om(n): return lambda p: next(e for e in p['fault_campaign']['omission']['entries'] if e['name']==n)
    add('header',lambda p:p.__setitem__('ok',False))
    add('enc_count',lambda p:p['optimized_encoding'].__setitem__('execution_count',9))
    add('ref',lambda p:enc('fork_three_capmask')(p)['reference_maximal_set'].pop())
    add('bounds',lambda p:enc('chain_with_empty_producer')(p).__setitem__('declared_bounds',{'P0':0,'P1':0}))
    add('report_bits',lambda p:enc('fork_three_capmask')(p).__setitem__('independent_slot_report_bits',0))
    add('lower_bound',lambda p:enc('diamond_four_producers')(p).__setitem__('independent_slot_payload_lower_bound_bits',0))
    add('joint_lower',lambda p:enc('diamond_four_producers')(p).__setitem__('joint_report_vector_lower_bound_bits',0))
    add('v2_total',lambda p:enc('single_chain_four')(p).__setitem__('total_closure_v2_bits',0))
    add('v1_total',lambda p:enc('single_chain_four')(p).__setitem__('stage5_v1_total_bits',0))
    add('delta',lambda p:enc('fork_two_complete')(p).__setitem__('delta_v2_minus_v1_bits',0))
    add('slotopt',lambda p:enc('fork_two_complete')(p).__setitem__('slot_optimal_within_declared_class',False))
    add('encsum',lambda p:p['optimized_encoding']['summary'].__setitem__('total_v2_bits',0))
    add('omission_stop',lambda p:om('fork_three_capmask')(p).__setitem__('stop_subsets',0))
    add('omission_nostop',lambda p:om('empty_all_two_producers')(p).__setitem__('no_stop_subsets',0))
    add('omission_unsafe',lambda p:om('fork_two_complete')(p).__setitem__('safety_failures',1))
    add('omission_minimal',lambda p:om('fork_two_complete')(p).__setitem__('minimal_liveness_failure_omissions',[]))
    add('omission_summary',lambda p:p['fault_campaign']['omission'].__setitem__('total_subsets_checked',0))
    add('dup_perm',lambda p:p['fault_campaign']['duplication_reordering']['cases'][0].__setitem__('permutations_checked',0))
    add('dup_unsafe',lambda p:p['fault_campaign']['duplication_reordering'].__setitem__('all_safe',False))
    add('crash',lambda p:p['fault_campaign']['crash_vs_slow'].__setitem__('stop_condition_holds',True))
    add('churn_output',lambda p:p['fault_campaign']['churn_epoch'].__setitem__('output_if_uncautious',['WRONG']))
    add('churn_unsafe',lambda p:p['fault_campaign']['churn_epoch'].__setitem__('unsafe_same_roster_new_epoch',False))
    add('churn_bits',lambda p:p['fault_campaign']['churn_epoch'].__setitem__('total_epoch_tag_bits_K2',0))
    add('summary_total',lambda p:p['summary'].__setitem__('total_v2_bits',0))
    return {'count':len(tests),'all_rejected':all(t['rejected'] for t in tests),'tests':tests}
