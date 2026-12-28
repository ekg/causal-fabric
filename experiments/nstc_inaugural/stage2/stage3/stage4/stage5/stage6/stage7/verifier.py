"""Independent verifier for Stage-7 two-observer delivery/forwarding lab."""
from __future__ import annotations
from itertools import product
import copy, json
MAX_CAP=2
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
    reports={p:(by[p][-1]['origin'] if by[p] else None) for p in roster}
    return ok,mx,min(MAX_CAP,len(mx)),reports
def _s0(msgs, roster):
    seen=set(); records={}; reports={}
    for m in msgs:
        key=(m.get('kind'),m.get('origin'),tuple(m.get('past',[])),m.get('producer'),m.get('final'))
        if key in seen: continue
        seen.add(key)
        if m['kind']=='record': records[m['origin']]=set(m['past'])
        else: reports[m['producer']]=m['final']
    D=set(records); P=set().union(*records.values()) if records else set()
    allrep=all(p in reports for p in roster); finals=[f for p in roster if p in reports for f in [reports[p]] if f is not None]
    cond=allrep and all(f in D or f in P for f in finals)
    if not cond: return {'stop':False,'exact':None,'cap':None}
    out=sorted(D-P); return {'stop':True,'exact':out,'cap':min(MAX_CAP,len(out))}
def _reports_present(msgs,roster): return all(any(m['kind']=='closure' and m['producer']==p for m in msgs) for p in roster)
def _max_records_present(msgs,maxima): return all(any(m['kind']=='record' and m.get('origin')==x for m in msgs) for x in maxima)
_REF_CACHE={}
def _sim_forward(msgs, roster, codes, cache):
    def dec(S):
        key=tuple(sorted(S))
        if key not in cache: cache[key]=_s0([msgs[i] for i in key],roster)
        return cache[key]
    A={i for i,c in enumerate(codes) if c in (1,3)}
    B={i for i,c in enumerate(codes) if c in (2,3)}
    pA=pB=None; oA=oB=None; steps=0; trace=[]
    while True:
        da=dec(A); db=dec(B)
        if pA is None and da['stop']: pA=steps; oA=(da['exact'],da['cap'])
        if pB is None and db['stop']: pB=steps; oB=(db['exact'],db['cap'])
        if A==B: break
        diff=sorted(A^B); i=diff[0]
        if i in A:
            B.add(i); action='A_to_B'
        else:
            A.add(i); action='B_to_A'
        steps+=1
        trace.append({'step':steps,'action':action,'message_index':i,'message':msgs[i],'A_size':len(A),'B_size':len(B)})
    du=dec(A)
    return {'phase_A':pA,'phase_B':pB,'output_A':oA,'output_B':oB,'steps':steps,'trace':trace,
            'union_size':len(A),'union_stop':du['stop'],'union_exact':du['exact'],'union_capped':du['cap'],
            'continued_after_local_cert':((pA is not None and pA<steps) or (pB is not None and pB<steps)),
            'different_cert_phases':(pA!=pB),'both_eventually_cert':(pA is not None and pB is not None)}

def independent_reference(pkg):
    keycache=json.dumps(pkg['executions'],sort_keys=True)
    if keycache in _REF_CACHE: return _REF_CACHE[keycache]
    out={}
    for ex in pkg['executions']:
        msgs=ex['messages']; m=len(msgs); roster=ex['roster']; ok,mx,cap,reps=_validate(ex)
        c={k:0 for k in ['total_assignments','local_A_stops','local_B_stops','both_local_stops','either_local_stops','merged_stops','no_merged_stop','complementary_recovery','merged_only','unsafe_certifications','agreement_failures','characterization_mismatches','forwarding_steps_total','forwarding_continued_after_local_cert','forwarding_different_cert_phases','forwarding_both_eventually_cert','forwarding_output_failures','forwarding_agreement_failures','forwarding_union_mismatch']}
        cache={}
        def decidx(S):
            key=tuple(sorted(S))
            if key not in cache: cache[key]=_s0([msgs[i] for i in key],roster)
            return cache[key]
        diag_total=diag_stop=diag_non=0
        for codes in product(range(4), repeat=m):
            IA={i for i,x in enumerate(codes) if x in (1,3)}; IB={i for i,x in enumerate(codes) if x in (2,3)}; IU={i for i,x in enumerate(codes) if x in (1,2,3)}
            A=[msgs[i] for i in sorted(IA)]; B=[msgs[i] for i in sorted(IB)]; U=[msgs[i] for i in sorted(IU)]
            dA=decidx(IA); dB=decidx(IB); dU=decidx(IU)
            c['total_assignments']+=1
            for d in (dA,dB,dU):
                if d['stop'] and (d['exact']!=mx or d['cap']!=cap): c['unsafe_certifications']+=1
            outs=[(d['exact'],d['cap']) for d in (dA,dB,dU) if d['stop']]
            if len(set(map(str,outs)))>1: c['agreement_failures']+=1
            fw=_sim_forward(msgs,roster,codes,cache)
            c['forwarding_steps_total']+=fw['steps']
            c['forwarding_continued_after_local_cert']+=int(fw['continued_after_local_cert'])
            c['forwarding_different_cert_phases']+=int(fw['different_cert_phases'])
            c['forwarding_both_eventually_cert']+=int(fw['both_eventually_cert'])
            if fw['phase_A'] is not None and fw['output_A']!=(mx,cap): c['forwarding_output_failures']+=1
            if fw['phase_B'] is not None and fw['output_B']!=(mx,cap): c['forwarding_output_failures']+=1
            if fw['phase_A'] is not None and fw['phase_B'] is not None and fw['output_A']!=fw['output_B']: c['forwarding_agreement_failures']+=1
            if fw['union_stop']!=dU['stop']: c['forwarding_union_mismatch']+=1
            for dataset in (A,B,U):
                if _s0(dataset,roster)['stop'] != (_reports_present(dataset,roster) and _max_records_present(dataset,mx)): c['characterization_mismatches']+=1
            sa,sb,su=dA['stop'],dB['stop'],dU['stop']
            c['local_A_stops']+=int(sa); c['local_B_stops']+=int(sb); c['both_local_stops']+=int(sa and sb)
            c['either_local_stops']+=int(sa or sb); c['merged_stops']+=int(su); c['no_merged_stop']+=int(not su)
            if su and not (sa and sb): c['complementary_recovery']+=1
            if su and not sa and not sb: c['merged_only']+=1
            if all(x in (0,3) for x in codes):
                diag_total+=1
                if su: diag_stop+=1
                else: diag_non+=1
        expected=[]
        for ev in ex['events']:
            expected.append({'kind':'record','origin':ev['origin'],'past':sorted(ev['past'])})
        for p in ex['roster']:
            expected.append({'kind':'closure','producer':p,'final':reps[p]})
        out[ex['name']]={'ok':ok,'mx':mx,'cap':cap,'reports':reps,'counts':c,'diag':{'subsets':diag_total,'stops':diag_stop,'non_stops':diag_non},'expected_messages':expected}
    _REF_CACHE[keycache]=out
    return out
def verify_package(pkg):
    errs=[]; refs=independent_reference(pkg)
    if pkg.get('ok') is not True or pkg.get('stage')!=7: errs.append('header')
    ents=pkg['executions']
    if len(ents)!=10: errs.append('family_count')
    for e in ents:
        n=e['name']; r=refs.get(n)
        if not r or not r['ok']: errs.append('invalid:'+n); continue
        if e.get('reference_maximal_set')!=r['mx'] or e.get('reference_capped')!=r['cap'] or e.get('closure_reports')!=r['reports']: errs.append('ref:'+n)
        if e.get('message_count')!=len(e.get('messages',[])): errs.append('message_count:'+n)
        if e.get('messages')!=r['expected_messages']: errs.append('messages_reconstructed:'+n)
        for k,val in r['counts'].items():
            if e.get('counts',{}).get(k)!=val: errs.append('count:'+n+':'+k)
        if e.get('diagonal_subset_checks')!=r['diag']: errs.append('diag:'+n)
        # witness structural checks: all assignments length m and valid codes
        m=e['message_count']
        for wk,w in e.get('witnesses',{}).items():
            if w is None: continue
            codes=w.get('assignment_codes',[])
            if len(codes)!=m or any(x not in (0,1,2,3) for x in codes): errs.append('witness_codes:'+n+':'+wk)
            # recompute witness stops/outputs
            A=[e['messages'][i] for i,x in enumerate(codes) if x in (1,3)]; B=[e['messages'][i] for i,x in enumerate(codes) if x in (2,3)]; U=[e['messages'][i] for i,x in enumerate(codes) if x in (1,2,3)]
            dA=_s0(A,e['roster']); dB=_s0(B,e['roster']); dU=_s0(U,e['roster'])
            if (w.get('local_A_stop'),w.get('local_B_stop'),w.get('merged_stop'))!=(dA['stop'],dB['stop'],dU['stop']): errs.append('witness_flags:'+n+':'+wk)
            if w.get('A_exact')!=dA['exact'] or w.get('B_exact')!=dB['exact'] or w.get('merged_exact')!=dU['exact']: errs.append('witness_outputs:'+n+':'+wk)
            def _mset(lst):
                return [m['kind']+':'+str(m.get('origin') or m.get('producer')) for m in lst]
            if w.get('A_set')!=_mset(A) or w.get('B_set')!=_mset(B) or w.get('U_set')!=_mset(U): errs.append('witness_sets:'+n+':'+wk)
            if w.get('reference_maximal_set')!=r['mx'] or w.get('reference_capped')!=r['cap']: errs.append('witness_ref:'+n+':'+wk)
            if wk=='complementary':
                if not (dU['stop'] and not (dA['stop'] and dB['stop']) and any(x==1 for x in codes) and any(x==2 for x in codes)): errs.append('witness_cat:'+n+':'+wk)
                fwref=_sim_forward(e['messages'],e['roster'],codes,{})
                fwrep=w.get('forwarding')
                if fwrep is None: errs.append('witness_forward_missing:'+n)
                else:
                    for kk in ['phase_A','phase_B','output_A','output_B','steps','trace','union_size','union_stop','union_exact','union_capped','continued_after_local_cert','different_cert_phases','both_eventually_cert']:
                        if json.dumps(fwrep.get(kk),sort_keys=True)!=json.dumps(fwref.get(kk),sort_keys=True): errs.append('witness_forward:'+n+':'+kk)
            if wk=='no_forward_progress' and not (dU['stop'] and not dA['stop'] and not dB['stop']): errs.append('witness_cat:'+n+':'+wk)
            if wk=='certify_forward_after' and not (dU['stop'] and dA['stop'] and not dB['stop']): errs.append('witness_cat:'+n+':'+wk)
            if wk=='different_prefix_both_local' and not (dA['stop'] and dB['stop'] and set(_mset(A))!=set(_mset(B))): errs.append('witness_cat:'+n+':'+wk)
            if wk=='globally_missing_essential':
                missing=[e['messages'][i] for i,x in enumerate(codes) if x==0]
                score=sum(1 for x in codes if x==3)
                if dU['stop'] or all(x not in (0,3) for x in codes) or not missing or w.get('missing_messages')!=missing or w.get('delivered_to_both_count')!=score or w.get('missing_message_count')!=len(missing) or (_reports_present(U,e['roster']) and _max_records_present(U,r['mx'])) or (len(e['messages'])>1 and score==0): errs.append('witness_cat:'+n+':'+wk)
    s=pkg['summary']
    exp={k:sum(r['counts'][k] for r in refs.values()) for k in next(iter(refs.values()))['counts']}
    exp['merged_only_no_forward']=exp.pop('merged_only')
    for k,val in exp.items():
        if s.get(k)!=val: errs.append('summary:'+k)
    for k,val in [('unsafe_certifications',0),('agreement_failures',0),('characterization_mismatches',0),('diagonal_subsets',518),('diagonal_stops',27),('diagonal_non_stops',491)]:
        if s.get(k)!=val: errs.append('summary_expect:'+k)
    if pkg.get('summary',{}).get('execution_count')!=10: errs.append('summary_exec')
    return not errs, {'errors':errs}
def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn,must_contain=None):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad)
        errlist=info.get('errors',[])
        good=(not ok) and (must_contain is None or any(must_contain in e for e in errlist))
        tests.append({'mutation':name,'rejected':good,'reason':errlist[:2]})
    def ent(n): return lambda p: next(e for e in p['executions'] if e['name']==n)
    add('header',lambda p:p.__setitem__('ok',False))
    add('family_count',lambda p:p['summary'].__setitem__('execution_count',9))
    add('ref',lambda p:ent('fork_three_capmask')(p)['reference_maximal_set'].pop())
    add('cap',lambda p:ent('fork_three_capmask')(p).__setitem__('reference_capped',1))
    add('reports',lambda p:ent('chain_with_empty_producer')(p)['closure_reports'].__setitem__('P1','P0#1'))
    add('msg_count',lambda p:ent('diamond_four_producers')(p).__setitem__('message_count',7))
    add('total_assignments',lambda p:ent('diamond_four_producers')(p)['counts'].__setitem__('total_assignments',65535))
    add('localA',lambda p:ent('fork_two_complete')(p)['counts'].__setitem__('local_A_stops',0))
    add('localB',lambda p:ent('fork_two_complete')(p)['counts'].__setitem__('local_B_stops',0))
    add('both_local',lambda p:ent('fork_two_with_empty_third')(p)['counts'].__setitem__('both_local_stops',99))
    add('either_local',lambda p:ent('single_chain_four')(p)['counts'].__setitem__('either_local_stops',0))
    add('merged_stops',lambda p:ent('fork_two_extend_p2')(p)['counts'].__setitem__('merged_stops',0))
    add('no_merged',lambda p:ent('fork_two_extend_p2')(p)['counts'].__setitem__('no_merged_stop',0))
    add('complementary',lambda p:ent('diamond_four_producers')(p)['counts'].__setitem__('complementary_recovery',0))
    add('merged_only',lambda p:ent('fork_two_complete')(p)['counts'].__setitem__('merged_only',0))
    add('unsafe',lambda p:ent('fork_two_complete')(p)['counts'].__setitem__('unsafe_certifications',1))
    add('agreement',lambda p:ent('fork_two_complete')(p)['counts'].__setitem__('agreement_failures',1))
    add('characterization',lambda p:ent('fork_two_complete')(p)['counts'].__setitem__('characterization_mismatches',1))
    add('diag_stops',lambda p:ent('fork_two_complete')(p)['diagonal_subset_checks'].__setitem__('stops',99))
    add('diag_non',lambda p:ent('fork_two_complete')(p)['diagonal_subset_checks'].__setitem__('non_stops',0))
    add('witness_codes',lambda p:ent('empty_all_two_producers')(p)['witnesses']['complementary'].__setitem__('assignment_codes',[]))
    add('witness_flags',lambda p:ent('chain_with_empty_producer')(p)['witnesses']['complementary'].__setitem__('merged_stop',False))
    add('summary_total',lambda p:p['summary'].__setitem__('total_assignments',0))
    add('summary_unsafe',lambda p:p['summary'].__setitem__('unsafe_certifications',1))
    add('record_past',lambda p:next(m for m in ent('chain_with_empty_producer')(p)['messages'] if m['kind']=='record' and m['origin']=='P0#2').__setitem__('past',[]),must_contain='messages_reconstructed')
    add('closure_payload',lambda p:next(m for m in ent('chain_with_empty_producer')(p)['messages'] if m['kind']=='closure' and m['producer']=='P0').__setitem__('final','P0#1'),must_contain='messages_reconstructed')
    add('message_count_mismatch',lambda p:ent('fork_two_complete')(p).__setitem__('message_count',99))
    add('witness_exact',lambda p:ent('fork_two_complete')(p)['witnesses']['complementary'].__setitem__('merged_exact',['WRONG']))
    add('forwarding_both',lambda p:p['summary'].__setitem__('forwarding_both_eventually_cert',0))
    return {'count':len(tests),'all_rejected':all(t['rejected'] for t in tests),'tests':tests}
