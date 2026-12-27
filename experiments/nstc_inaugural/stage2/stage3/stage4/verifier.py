"""Independent verifier for Stage-4 deadline/routing and metadata-encoding lab."""
from __future__ import annotations
from functools import lru_cache
import copy, json

MAX_CAP=2
def _ceil_log2(n):
    if n<=1: return 0
    b=0; x=1
    while x<n: x<<=1; b+=1
    return b
def _origin(p,l): return '%d:%d'%(p,l)

def _reconstruct(entry, with_record=False):
    pl=entry['spec']['proc_labels']; raw=entry['spec']['msg_edges']
    events=[]; by_proc=[]
    for p,labs in enumerate(pl):
        ids=[]
        for i,lab in enumerate(labs):
            ids.append(len(events)); events.append({'id':len(events),'proc':p,'local':i,'label':lab})
        by_proc.append(ids)
    n=len(events); edges=[]; medges=[]
    for p,ids in enumerate(by_proc):
        for a,b in zip(ids,ids[1:]): edges.append((a,b))
    for sp,si,rp,ri in raw:
        s=by_proc[sp][si]; r=by_proc[rp][ri]
        medges.append({'from':s,'to':r,'from_proc':sp,'from_local':si,'to_proc':rp,'to_local':ri}); edges.append((s,r))
    reach=[[False]*n for _ in range(n)]
    for u,v in edges: reach[u][v]=True
    for k in range(n):
        for i in range(n):
            if reach[i][k]:
                for j in range(n):
                    if reach[k][j]: reach[i][j]=True
    pre=[0]*n
    for u,v in edges: pre[v]|=1<<u
    b=[e['id'] for e in events if e['label']=='b']; assert len(b)==1
    recs=[]
    if with_record:
        for e in entry['record_edges']:
            recs.append({'from':e['from'],'to':e['to']})
    return {'events':events,'medges':medges,'n':n,'reach':reach,'pre':pre,'b':b[0],'P':len(pl),'record_edges':recs}

def _schedules(pre,n,limit=250000):
    full=(1<<n)-1
    @lru_cache(None)
    def dp(mask):
        if mask==full: return 1
        return sum(dp(mask|(1<<x)) for x in range(n) if not (mask>>x)&1 and (pre[x]&~mask)==0)
    if dp(0)>limit: raise RuntimeError('schedule_limit')
    out=[]; cur=[]
    def rec(mask):
        if mask==full: out.append(tuple(cur)); return
        for x in range(n):
            if not (mask>>x)&1 and (pre[x]&~mask)==0:
                cur.append(x); rec(mask|(1<<x)); cur.pop()
    rec(0); return out

def _ref(recon):
    ev=recon['events']; reach=recon['reach']; b=recon['b']; vis=[e for e in ev if e['label'] in ('a','b')]
    covers=[]
    for p in vis:
        if p['label']=='a' and reach[p['id']][b] and not any(q['id']!=p['id'] and q['id']!=b and reach[p['id']][q['id']] and reach[q['id']][b] for q in vis):
            covers.append(p['id'])
    return {'cover_ids':sorted(covers),'stat':min(MAX_CAP,len(covers))}

def _sim(entry,recon,schedule):
    ev=recon['events']; n=recon['n']; monproc=0
    mode=entry.get('record_payload_mode','known')
    outgoing={i:[] for i in range(n)}
    for idx,e in enumerate(recon['record_edges']): outgoing[e['from']].append((e['to'],idx))
    inbox={i:[] for i in range(n)}; known=[dict() for _ in range(recon['P'])]; payload=[0]*len(recon['record_edges'])
    at_b=None; at_w=None
    wait_ev=max(e['id'] for e in ev if e['proc']==monproc and e['local']==max(x['local'] for x in ev if x['proc']==monproc))
    for eid in schedule:
        e=ev[eid]; p=e['proc']
        for m in inbox[eid]: known[p].update(m)
        if e['label']=='a':
            o=_origin(p,e['local']); known[p][o]=frozenset(known[p].keys())
        if eid==recon['b']: at_b={k:frozenset(v) for k,v in known[p].items()}
        if eid==wait_ev: at_w={k:frozenset(v) for k,v in known[p].items()}
        if mode=='own':
            sm={}
            if e['label']=='a':
                o=_origin(p,e['local']); sm[o]=frozenset(known[p][o])
        else:
            sm={k:frozenset(v) for k,v in known[p].items()}
        for to,mi in outgoing[eid]:
            inbox[to].append({k:frozenset(v) for k,v in sm.items()}); payload[mi]+=len(sm)
    def dec(recs):
        origins=set(recs); dom=set()
        for v in recs.values(): dom|=set(v)
        mx=sorted(origins-dom); return min(MAX_CAP,len(mx)),mx
    ob,mb=dec(at_b); ow,mw=dec(at_w)
    return {'records_at_b':{k:sorted(v) for k,v in sorted(at_b.items())},'records_at_wait':{k:sorted(v) for k,v in sorted(at_w.items())},
            'repair_at_b':ob,'repair_at_wait':ow,'payload':payload,'maximal_b':mb,'maximal_wait':mw}

def _vc(recon):
    ev=recon['events']; n=recon['n']; P=recon['P']; reach=recon['reach']
    table=[]
    for e in ev:
        vc=[]
        for p in range(P):
            m=0
            for f in ev:
                if f['proc']==p and (f['id']==e['id'] or reach[f['id']][e['id']]): m=max(m,f['local']+1)
            vc.append(m)
        table.append(vc)
    exact=True
    for a in ev:
        for b in ev:
            if a['id']==b['id']: continue
            pred=reach[a['id']][b['id']]
            va=table[a['id']]; vb=table[b['id']]
            vc=all(x<=y for x,y in zip(va,vb)) and va!=vb
            if pred!=vc: exact=False
    recs=[( _origin(e['proc'],e['local']), table[e['id']], e['id']) for e in ev if e['label']=='a']
    mx=[]; dom=[]
    for r in recs:
        isdom=False
        for o in recs:
            if o[0]==r[0]: continue
            if all(x<=y for x,y in zip(r[1],o[1])): isdom=True; break
        (dom if isdom else mx).append(r[0])
    return {'exact':exact,'maximal':sorted(mx),'repair':min(MAX_CAP,len(mx)),'table':table}

def independent_reference(pkg):
    out={}
    for e in pkg['deadline_slice']['executions']:
        recon=_reconstruct(e,with_record=True); scheds=_schedules(recon['pre'],recon['n']); ref=_ref(recon)
        sims=[_sim(e,recon,s) for s in scheds]
        origins_a={ _origin(ev['proc'],ev['local']) for ev in recon['events'] if ev['label']=='a'}
        covers=sorted(_origin(recon['events'][i]['proc'],recon['events'][i]['local']) for i in ref['cover_ids'])
        delivered_b=set(sims[0]['records_at_b']); delivered_w=set(sims[0]['records_at_wait'])
        out[e['name']]={'recon':recon,'sched_count':len(scheds),'ref':ref,'sims':sims,'origins_a':origins_a,'covers':covers,
                        'delivered_b':delivered_b,'delivered_w':delivered_w,
                        'inv':len({json.dumps(s['records_at_b'],sort_keys=True) for s in sims})==1 and len({json.dumps(s['records_at_wait'],sort_keys=True) for s in sims})==1 and len({s['repair_at_b'] for s in sims})==1 and len({s['repair_at_wait'] for s in sims})==1 and len({tuple(s['payload']) for s in sims})==1}
    # VC over Stage3 executions from committed Stage3 results stored specs? Reconstruct from reported entries? We need specs; stage4 encoding entries lack specs! We must include specs in stage4 encoding entries to verify independently. We'll add specs/full data to encoding entries in core.
    return out

def verify_package(pkg):
    errs=[]; refs=independent_reference(pkg)
    if pkg.get('ok') is not True or pkg.get('stage')!=4: errs.append('header')
    ds=pkg['deadline_slice']; ents=ds['executions']
    if ds.get('execution_count')!=len(ents) or len(ents)!=8: errs.append('deadline_count')
    if ds.get('total_schedules_checked')!=sum(refs[e['name']]['sched_count'] for e in ents): errs.append('deadline_schedules')
    if ds.get('all_executions_fully_checked') is not True or not all(refs[e['name']]['inv'] for e in ents): errs.append('deadline_invariance')
    total=0; uncapped_eq=True; capped_all=True; capped_le2=True; masked_count=0; wait_complete=True
    for e in ents:
        r=refs[e['name']]; total+=r['sched_count']; s=r['sims'][0]
        if e.get('schedule_count')!=r['sched_count'] or e.get('all_schedules_checked') is not True or e.get('schedule_invariant') is not True: errs.append('deadline_sched:'+e['name'])
        if e.get('reference',{}).get('capped_visible_predecessors')!=r['ref']['stat'] or e.get('reference',{}).get('cover_ids')!=r['ref']['cover_ids']: errs.append('deadline_ref:'+e['name'])
        if e.get('repair_at_b')!=s['repair_at_b'] or e.get('repair_at_wait')!=s['repair_at_wait']: errs.append('deadline_repair:'+e['name'])
        if e.get('monitor_records_at_b')!=s['records_at_b'] or e.get('monitor_records_at_wait')!=s['records_at_wait']: errs.append('deadline_records:'+e['name'])
        if e.get('payload_counts_per_record_edge')!=s['payload']: errs.append('deadline_payload:'+e['name'])
        if e.get('matches_reference_at_b')!=(s['repair_at_b']==r['ref']['stat']) or e.get('matches_reference_at_wait')!=(s['repair_at_wait']==r['ref']['stat']): errs.append('deadline_match:'+e['name'])
        cb=all(o in r['delivered_b'] for o in r['covers']); cw=all(o in r['delivered_w'] for o in r['covers'])
        if e.get('covers_delivered_at_b')!=cb or e.get('covers_delivered_at_wait')!=cw or e.get('condition_holds_at_b')!=cb or e.get('condition_holds_at_wait')!=cw: errs.append('deadline_condition:'+e['name'])
        if e.get('missing_visible_a_at_b')!=sorted(r['origins_a']-r['delivered_b']) or e.get('missing_visible_a_at_wait')!=sorted(r['origins_a']-r['delivered_w']): errs.append('deadline_missing:'+e['name'])
        if e.get('maximal_origins_at_b')!=s['maximal_b'] or e.get('maximal_origins_at_wait')!=s['maximal_wait']: errs.append('deadline_maximal:'+e['name'])
        ub=(s['maximal_b']==r['covers']); uw=(s['maximal_wait']==r['covers'])
        if e.get('uncapped_identity_matches_at_b')!=ub or e.get('uncapped_identity_matches_at_wait')!=uw: errs.append('deadline_uncapped:'+e['name'])
        if e.get('cover_count')!=len(r['covers']) or e.get('capped_output_at_b')!=s['repair_at_b'] or e.get('capped_masked_at_b')!=((not cb) and (s['repair_at_b']==r['ref']['stat'])): errs.append('deadline_masked:'+e['name'])
        if cb!=ub or cw!=uw: uncapped_eq=False
        if cb!=(s['repair_at_b']==r['ref']['stat']) or cw!=(s['repair_at_wait']==r['ref']['stat']):
            capped_all=False
            if len(r['covers'])<=2: capped_le2=False
        if (not cb) and s['repair_at_b']==r['ref']['stat']: masked_count+=1
        wait_complete = wait_complete and (r['origins_a']==r['delivered_w'])
    if ds.get('correctness_condition_equiv_all') is not True or not uncapped_eq or ds.get('uncapped_identity_condition_equiv_all') is not True: errs.append('condition_equiv')
    if ds.get('capped_equivalence_for_cover_count_le_2') is not True or not capped_le2: errs.append('capped_le2_equiv')
    if ds.get('capped_equivalence_all_including_masked')!=capped_all: errs.append('capped_all_flag')
    if ds.get('capped_masked_witness_count')!=masked_count: errs.append('masked_count')
    if ds.get('all_records_complete_at_wait') is not True or not wait_complete: errs.append('wait_complete')
    # encoding comparison entries contain specs
    enc=pkg.get('encoding_comparison',{}); ee=enc.get('entries',[])
    if len(ee)!=19: errs.append('enc_count')
    vc_cheaper=0; exp_cheaper=0; tie=0; all_exact=True; all_rep=True; all_delta=True
    for e in ee:
        if 'spec' not in e or 'schedules' not in e: errs.append('enc_spec_missing:'+e.get('name','?')); continue
        recon=_reconstruct({'spec':e['spec']},with_record=False); scheds=_schedules(recon['pre'],recon['n']); ref=_ref(recon); vc=_vc(recon)
        all_exact &= vc['exact']; all_rep &= (vc['repair']==ref['stat'])
        if e.get('vc_exact_causality')!=vc['exact'] or e.get('vc_repair_output')!=vc['repair'] or e.get('vc_repair_matches_reference')!=(vc['repair']==ref['stat']) or e.get('reference_capped')!=ref['stat'] or e.get('maximal_origins')!=vc['maximal']:
            errs.append('enc_vc:'+e['name'])
        ev=recon['events']; n=recon['n']; P=recon['P']; max_ep=max(sum(1 for x in ev if x['proc']==p) for p in range(P))
        oid=(_ceil_log2(P) if P>1 else 0)+_ceil_log2(max_ep+1); coord=_ceil_log2(max_ep+1); vc_bits=P*coord; past=n
        # simulate known payload/monitor/relay counts independently via _sim using Stage3 all message edges as record edges? easier use stored schedule data? simulate all messages as records like stage3 provenance
        recs_all=[{'from':m['from'],'to':m['to']} for m in recon['medges']]
        # independent propagate known over all causal message edges (same as stage3)
        tmp={'spec':e['spec'],'record_payload_mode':'known'}
        r2=_reconstruct(tmp,with_record=False); r2['record_edges']=recs_all
        # use a temporary schedule sim-like with mode known, but monitor wait event in Stage3 is b(last)
        # implement propagation from independent _sim needing deadline/wait; easier reuse _sim with r2 and wait=max monitor event
        # _sim expects entry mode and b/wait; compute manually:
        events=recon['events']; n=recon['n']; P=recon['P']; mon=0
        out_map={i:[] for i in range(n)}
        for mi,me in enumerate(recon['medges']): out_map[me['from']].append((me['to'],mi))
        inbox={i:[] for i in range(n)}; known=[dict() for _ in range(P)]; pay=[0]*len(recon['medges']); snap=None
        schedule=scheds[0]
        b=recon['b']
        for eid in schedule:
            evv=events[eid]; p=evv['proc']
            for mm in inbox[eid]: known[p].update(mm)
            if evv['label']=='a':
                o=_origin(p,evv['local']); known[p][o]=frozenset(known[p].keys())
            if eid==b: snap={k:frozenset(v) for k,v in known[p].items()}
            sm={k:frozenset(v) for k,v in known[p].items()}
            for to,mi in out_map[eid]: inbox[to].append(dict(sm)); pay[mi]+=len(sm)
        payload_occ=sum(pay); unique_mon=len(snap); relay_recs=sum(len(known[p]) for p in range(P) if p!=mon)
        init=P*_ceil_log2(P)+P*_ceil_log2(max_ep+1)+n+1; lp=len(recon['medges'])*_ceil_log2(n+1)
        def total(meta):
            rb=oid+meta; return init+(unique_mon*rb+n)+(relay_recs*rb+(P-1)*n)+(lp+payload_occ*rb)+2
        old=total(past); new=total(vc_bits)
        if (e.get('origin_id_bits'),e.get('past_bitset_bits'),e.get('vc_coordinate_bits'),e.get('vc_bits'),e.get('payload_record_occurrences'),e.get('monitor_unique_records'),e.get('relay_unique_records'),e.get('explicit_pastset_total_bits'),e.get('vector_clock_total_bits')) != (oid,past,coord,vc_bits,payload_occ,unique_mon,relay_recs,old,new):
            errs.append('enc_costs:'+e['name'])
        if e.get('delta_total_vc_minus_explicit')!=new-old or e.get('delta_formula_check')!=(payload_occ+unique_mon+relay_recs)*(vc_bits-past): errs.append('enc_delta:'+e['name'])
        if e.get('vc_cheaper')!=(new<old) or e.get('explicit_cheaper')!=(old<new) or e.get('tie')!=(new==old): errs.append('enc_flag:'+e['name'])
        vc_cheaper+=int(new<old); exp_cheaper+=int(old<new); tie+=int(new==old)
    if enc.get('summary',{}).get('vc_cheaper_count')!=vc_cheaper or enc['summary'].get('explicit_cheaper_count')!=exp_cheaper or enc['summary'].get('tie_count')!=tie: errs.append('enc_summary_counts')
    if enc['summary'].get('all_vc_exact_causality') is not True or not all_exact: errs.append('vc_exact')
    if enc['summary'].get('all_vc_repair_correct') is not True or not all_rep: errs.append('vc_repair')
    if enc['summary'].get('delta_formula_all_match') is not True or not all_delta: errs.append('delta_all')
    anc=enc.get('analytic_chain_fork',[])
    if len(anc)!=7: errs.append('analytic_len')
    for row in anc:
        m=row['m']; vc_c=2*_ceil_log2(m+2); vc_f=(m+1)*_ceil_log2(m+2)
        if row['chain']['vc_bits']!=vc_c or row['chain']['past_bits']!=2*m+1 or row['fork']['vc_bits']!=vc_f or row['fork']['past_bits']!=2*m+1 or row['chain'].get('e_max')!=m+1 or row['fork'].get('e_max')!=m+1: errs.append('analytic:'+str(m))
        if row['chain']['vc_cheaper']!=(vc_c<2*m+1) or row['fork']['vc_cheaper']!=(vc_f<2*m+1): errs.append('analytic_flag:'+str(m))
    return not errs, {'errors':errs}

def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'reason':info.get('errors',[])[:2]})
    def ent(n): return lambda p: next(e for e in p['deadline_slice']['executions'] if e['name']==n)
    def enc(n): return lambda p: next(e for e in p['encoding_comparison']['entries'] if e['name']==n)
    add('header',lambda p:p.__setitem__('ok',False))
    add('deadline_count',lambda p:p['deadline_slice'].__setitem__('execution_count',6))
    add('deadline_sched',lambda p:ent('late_maximal_fork_m2')(p).__setitem__('schedule_count',99))
    add('deadline_ref',lambda p:ent('late_maximal_fork_m2')(p)['reference'].__setitem__('capped_visible_predecessors',1))
    add('deadline_repair_b',lambda p:ent('late_dominated_past_only_m2')(p).__setitem__('repair_at_b',0))
    add('deadline_condition',lambda p:ent('late_maximal_fork_m2')(p).__setitem__('covers_delivered_at_b',True))
    add('deadline_records',lambda p:ent('late_both_fork_m2')(p)['monitor_records_at_wait'].__setitem__('x',[]))
    add('deadline_missing',lambda p:ent('late_source_two_relays')(p).__setitem__('missing_visible_a_at_b',[]))
    add('deadline_payload',lambda p:ent('late_dominated_chain_m2')(p).__setitem__('payload_counts_per_record_edge',[0]))
    add('wait_complete',lambda p:p['deadline_slice'].__setitem__('all_records_complete_at_wait',False))
    add('condition_equiv',lambda p:p['deadline_slice'].__setitem__('correctness_condition_equiv_all',False))
    add('enc_spec_missing',lambda p:enc('chain_m2')(p).pop('spec',None))
    add('vc_exact',lambda p:enc('fork_m2')(p).__setitem__('vc_exact_causality',False))
    add('vc_repair',lambda p:enc('chain_m3')(p).__setitem__('vc_repair_output',2))
    add('enc_costs',lambda p:enc('fork_m2')(p).__setitem__('vector_clock_total_bits',0))
    add('enc_delta',lambda p:enc('chain_m3')(p).__setitem__('delta_formula_check',999))
    add('enc_flag',lambda p:enc('chain_m2')(p).__setitem__('vc_cheaper',False))
    add('enc_summary',lambda p:p['encoding_comparison']['summary'].__setitem__('vc_cheaper_count',999))
    add('analytic_formula',lambda p:p['encoding_comparison']['analytic_chain_fork'][0]['chain'].__setitem__('vc_bits',0))
    add('header_stage',lambda p:p.__setitem__('stage',3))
    add('capped_masked_count',lambda p:p['deadline_slice'].__setitem__('capped_masked_witness_count',0))
    add('uncapped_identity',lambda p:ent('late_fork_m3_one_cover_missing')(p).__setitem__('uncapped_identity_matches_at_b',True))
    return {'count':len(tests),'all_rejected':all(t['rejected'] for t in tests),'tests':tests}
