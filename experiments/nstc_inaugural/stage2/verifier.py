"""Independent verifier for Stage-2 observer/identifiability laboratory."""
from __future__ import annotations
import copy, json
from collections import defaultdict, Counter
from fractions import Fraction
from experiments.nstc_inaugural.exact_lab import core as e1

PROPS=('height','width','serial','tick_layered','equigraded','ranked')

def _words(w):
    if any(x is None for x in w.labels):
        return tuple(e1.projected_language_strings(w.n,w.relations,w.labels))
    return tuple(e1.language_strings(e1.language_mask(w),w.n,w.k))

def _induced(w):
    obs=[i for i in range(w.n) if w.labels[i] is not None]
    idx={o:j for j,o in enumerate(obs)}
    pairs=[(idx[i],idx[j]) for i,j in e1.relation_pairs(w.n,w.relations) if i in idx and j in idx]
    n=len(obs); rel=e1.transitive_closure_from_edges(n,pairs) if n else 0
    return e1.World(n=n,k=w.k,relations=rel,labels=tuple(int(w.labels[i]) for i in obs))

def _local(w,t,cap):
    ind=_induced(w); covers=e1._covers(ind.n,ind.relations) if ind.n else []
    pred=defaultdict(list)
    for p,e in covers: pred[e].append(int(ind.labels[p]))
    views=[]; msgs=0; stored=0; targets=0
    for e in range(ind.n):
        if int(ind.labels[e])!=t: continue
        targets+=1; ps=sorted(pred.get(e,[])); msgs+=len(ps); v=tuple(ps[:cap]); stored+=len(v); views.append(v)
    return tuple(sorted(views)), {'targets':targets,'messages':msgs,'stored':stored}

def _target(w): return 1 if w.k>=2 else 0

def _groups(worlds, fn):
    g=defaultdict(list)
    for w in worlds: g[(w.n,w.k,fn(w))].append(w)
    return g

def _domain():
    ws=[]
    for n in (1,2,3):
        for k in (1,2,3):
            for w in e1.enumerate_world_classes(n,k): ws.append(w)
    silent=e1.silent_extension_experiment(4); cs=[]
    for fam,key in [('chain','chain_prelude'),('anti','antichain_extension')]:
        for row in silent[key]['rows']:
            rel=e1.encode_relation_pairs(row['n_with_silent'],[tuple(x) for x in row['relations']])
            m=row['m']; labels=tuple([None]*m+[0,1]) if fam=='chain' else tuple([0,1]+[None]*m)
            cs.append((fam,m,e1.World(n=row['n_with_silent'],k=2,relations=rel,labels=labels)))
    return ws,cs

def independent_reference():
    rows=[e1.census_row(n,k) for n in e1.N_GRID for k in e1.K_GRID]
    base={'settings':len(rows),'language_classes':sum(r['language_classes'] for r in rows),
          'proper_classes':sum(r['proper_language_classes'] for r in rows),
          'worlds':sum(r['world_classes'] for r in rows)}
    ws,cs=_domain()
    # required
    req={}
    for name,n,k,words in [('aab',3,2,[(0,0,1)]),('aab_aba',3,2,[(0,0,1),(0,1,0)]),('abc_acb_bac',3,3,[(0,1,2),(0,2,1),(1,0,2)])]:
        mask=0
        for x in words: mask|=1<<e1.word_to_index(x,k)
        ww=[w for w in e1.enumerate_world_classes(n,k) if e1.language_mask(w)==mask]
        req[name]={'n':n,'k':k,'count':len(ww),'worlds':ww,'mask':mask}
    obs_fns={
      'full_language':lambda w:_words(w),
      'partial_prefix_last':lambda w:tuple(sorted({(s[0],s[-1]) for s in _words(w) if s})),
      'partial_adjacent_pairs':lambda w:tuple(sorted({(s[i],s[i+1]) for s in _words(w) for i in range(len(s)-1)})),
      'partial_word_count':lambda w:len(_words(w)),
      'local_cap0':lambda w:_local(w,_target(w),0)[0],
      'local_cap1':lambda w:_local(w,_target(w),1)[0],
      'local_cap2':lambda w:_local(w,_target(w),2)[0],
    }
    groups={name:_groups(ws,fn) for name,fn in obs_fns.items()}
    # obstruction pairs
    obst={}
    for name in ['partial_prefix_last','partial_adjacent_pairs','partial_word_count']:
        bad=0
        for i,a in enumerate(ws):
            for b in ws[i+1:]:
                if _words(a)==_words(b) and obs_fns[name](a)!=obs_fns[name](b): bad+=1
        obst[name]=bad
    fullgroups={}
    for w in ws: fullgroups.setdefault((w.n,w.k,_words(w)),set()).add(_local(w,_target(w),2)[0])
    split=sum(1 for v in fullgroups.values() if len(v)>1)
    mask_aab=1<<e1.word_to_index((0,0,1),2)
    aabw=[w for w in e1.enumerate_world_classes(3,2) if e1.language_mask(w)==mask_aab]
    ordered=sorted(aabw,key=lambda w:(e1.poset_height(w.n,w.relations),e1.relation_pairs(w.n,w.relations)))
    fork=ordered[0]
    chain=ordered[-1]
    lv={k:{cap:_local(w,1,cap)[0] for cap in (0,1,2)} for k,w in [('chain',chain),('fork',fork)]}
    # silent
    silent_inv={}
    for name,fn in obs_fns.items():
        vals=[_norm(fn(c[2])) for c in cs]
        silent_inv[name]=all(v==vals[0] for v in vals)
    silent_props={p:len({e1.world_properties(c[2])[p] for c in cs}) for p in PROPS}
    # single run counts
    single={}
    for name,rec in req.items():
        single[name]={}
        n,k=rec['n'],rec['k']; mask=rec['mask']
        words=e1.language_strings(mask,n,k)
        for word in words:
            poss=[w for w in e1.enumerate_world_classes(n,k) if word in e1.language_strings(e1.language_mask(w),n,k)]
            single[name][word]=len(poss)
    silent_word=sum(1 for c in cs if 'ab' in e1.projected_language_strings(c[2].n,c[2].relations,c[2].labels))
    # max immediate predecessors over all induced observed worlds
    max_indeg=0
    cap2_uncapped=True
    for w in ws:
        ind=_induced(w); covers=e1._covers(ind.n,ind.relations) if ind.n else []
        cnt=[0]*ind.n
        for p,e in covers: cnt[e]+=1
        if cnt: max_indeg=max(max_indeg,max(cnt))
        for cap in (2,):
            if _local(w,_target(w),2)[0] != _local(w,_target(w),10)[0]: cap2_uncapped=False
    # resource and single-run property facts
    silent_ranked_vals={e1.world_properties(c[2])['ranked'] for c in cs}
    single_props={}
    for name,rec in req.items():
        single_props[name]={}
        n,k=rec['n'],rec['k']; mask=rec['mask']
        for word in e1.language_strings(mask,n,k):
            poss=[w for w in e1.enumerate_world_classes(n,k) if word in e1.language_strings(e1.language_mask(w),n,k)]
            single_props[name][word]={'fully_identifies':all(len({e1.world_properties(w)[p] for w in poss})<=1 for p in PROPS),
                                      'count':len(poss)}
    return {'base':base,'domain_counts':[len(ws),len(cs)],'req':req,'obs':obs_fns,'groups':groups,
            'obst':obst,'split':split,'chain':chain,'fork':fork,'lv':lv,'silent_inv':silent_inv,
            'silent_props':silent_props,'silent_word':silent_word,'single':single,'single_props':single_props,'cs':cs,
            'silent_variation':{p:sorted({str(e1.world_properties(c[2])[p]) for c in cs}) for p in PROPS},
            'max_indeg':max_indeg,'cap2_uncapped':cap2_uncapped,'silent_ranked':silent_ranked_vals}

def _ceil_log2(n):
    if n<=1: return 0
    b=0; x=1
    while x<n: x<<=1; b+=1
    return b

def _norm(x):
    if isinstance(x,dict): return {str(k):_norm(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [_norm(v) for v in x]
    return x

def verify_package(pkg):
    errs=[]; ref=independent_reference()
    if pkg.get('ok') is not True: errs.append('ok')
    b=pkg.get('baseline_stage1_reproduction',{})
    if not (b.get('ok') is True and b.get('settings')==15 and b.get('total_language_classes')==3018 and b.get('proper_language_classes')==2366 and b.get('total_worlds')==13088): errs.append('baseline')
    d=pkg.get('domain',{})
    if [d.get('observable_world_count'),d.get('silent_control_world_count'),d.get('total_domain_count')] != ref['domain_counts']+[sum(ref['domain_counts'])]: errs.append('domain_counts')
    rq=d.get('required_language_controls',{})
    for name,rec in ref['req'].items():
        if rq.get(name,{}).get('realization_count')!=rec['count']: errs.append('req:'+name)
        if rq.get(name,{}).get('n')!=rec['n'] or rq.get(name,{}).get('k')!=rec['k']: errs.append('req_meta:'+name)
    o=pkg.get('observer_comparison',{})
    obs=o.get('observers',{})
    for name in ref['obs']:
        if obs.get(name,{}).get('class_count')!=len(ref['groups'][name]): errs.append('class:'+name)
        # full equivalence partition + replayable members + forced/ambiguous counts
        pc=obs.get(name,{}).get('equivalence_classes',[])
        if len(pc)!=len(ref['groups'][name]): errs.append('partition_count:'+name)
        def _wkey(w): return json.dumps(_norm(e1.world_record(w)),sort_keys=True)
        ref_part=sorted(sorted(_wkey(w) for w in ws) for ws in ref['groups'][name].values())
        pkg_part=sorted(sorted(json.dumps(_norm(m),sort_keys=True) for m in cl.get('members',[])) for cl in pc)
        if pkg_part!=ref_part: errs.append('partition_members:'+name)
        for prop in PROPS:
            vals_by_cls=[]
            for ws in ref['groups'][name].values():
                vals=sorted({e1.world_properties(w)[prop] for w in ws},key=lambda x:(str(type(x)),x))
                vals_by_cls.append(vals)
            amb=sum(len(v)>1 for v in vals_by_cls); forced=len(vals_by_cls)-amb
            ft=sum(len(v)==1 and isinstance(v[0],bool) and v[0] is True for v in vals_by_cls); ff=sum(len(v)==1 and isinstance(v[0],bool) and v[0] is False for v in vals_by_cls)
            pa=obs.get(name,{}).get('property_ambiguity',{}).get(prop,{})
            if (pa.get('ambiguous_classes'),pa.get('forced_classes'),pa.get('forced_true_classes'),pa.get('forced_false_classes'))!=(amb,forced,ft,ff):
                errs.append('forced_counts:'+name+':'+prop)
    f=o.get('factoring_obstruction_checks',{})
    if any(f.get('same_language_pairs_with_different_log_derived_observation',{}).get(n)!=0 for n in ref['obst']) or f.get('all_zero_required') is not True:
        errs.append('obstruction')
    g=o.get('local_information_gain',{})
    if g.get('full_language_classes_split_by_local_cap2')!=ref['split']: errs.append('local_split')
    pair=g.get('same_language_pair_aab',{})
    for cap in (0,1,2):
        if _norm(pair.get('chain_views_cap0_cap1_cap2',{}).get(str(cap))) != _norm([[int(x) for x in v] for v in ref['lv']['chain'][cap]]): errs.append('chain_view:'+str(cap))
        if _norm(pair.get('fork_views_cap0_cap1_cap2',{}).get(str(cap))) != _norm([[int(x) for x in v] for v in ref['lv']['fork'][cap]]): errs.append('fork_view:'+str(cap))
    if not (pair.get('cap0_equal')==(ref['lv']['chain'][0]==ref['lv']['fork'][0]) and pair.get('cap1_equal')==(ref['lv']['chain'][1]==ref['lv']['fork'][1]) and pair.get('cap2_equal')==(ref['lv']['chain'][2]==ref['lv']['fork'][2])): errs.append('cap_equalities')
    if pair.get('cap0_equal') is not True or pair.get('cap1_equal') is not True or pair.get('cap2_equal') is not False: errs.append('threshold_pair')
    t=o.get('tight_resource_threshold',{})
    if t.get('threshold_cap_slots_per_target_event')!=ref['max_indeg'] or t.get('max_immediate_predecessors_per_event_in_domain')!=ref['max_indeg'] or ref['cap2_uncapped'] is not True: errs.append('threshold_meta')
    s=pkg.get('silent_controls',{}).get('observer_invariance',{})
    for name in ref['silent_inv']:
        if s.get(name,{}).get('all_silent_controls_equal')!=ref['silent_inv'][name]: errs.append('silent_inv:'+name)
        if ref['silent_inv'][name] is not True: errs.append('silent_not_invariant:'+name)
    if any(ref['silent_props'][p] < 2 for p in ('height','width','tick_layered','serial','equigraded')) or ref['silent_props']['ranked']!=1 or ref['silent_ranked']!={True}:
        errs.append('silent_props_not_varying')
    sp=pkg.get('silent_controls',{}).get('property_variation_including_silent',{})
    if any(len(sp.get(p,[]))<2 for p in ('height','width','tick_layered')): errs.append('silent_props_metadata')
    for p in PROPS:
        if _norm(sp.get(p)) != _norm(ref['silent_variation'][p]): errs.append('silent_props_metadata:'+p)
    # single run
    sr=pkg.get('single_run_inference',{})
    for name,dictw in ref['single'].items():
        rr=sr.get(name,{})
        for word,count in dictw.items():
            if rr.get(word,{}).get('possible_world_count')!=count: errs.append('single:'+name+':'+word)
    if sr.get('silent_controls',{}).get('possible_world_count')!=ref['silent_word']: errs.append('single_silent')
    for name,d in ref['single_props'].items():
        for word,v in d.items():
            if sr.get(name,{}).get(word,{}).get('fully_identifies')!=v['fully_identifies'] or v['fully_identifies'] is not False:
                errs.append('single_fully_identifies:'+name+':'+word)
    # resource accounting spot verification
    ra=pkg.get('resource_accounting',{})
    for name,rec in ref['req'].items():
        entries=ra.get(name,[])
        if len(entries)!=rec['count']*3: errs.append('resource_len:'+name); continue
        for ent in entries:
            w=rec['worlds'][ent.get('realization_index',0)] if isinstance(ent.get('realization_index'),int) and ent['realization_index']<len(rec['worlds']) else None
            if w is None: errs.append('resource_idx'); continue
            cap=ent.get('cap')
            view,st=_local(w,_target(w),cap)
            ind=_induced(w); covers=e1._covers(ind.n,ind.relations) if ind.n else []
            inc={}
            for pr,ev in covers: inc.setdefault(ev,[]).append(pr)
            targ=[ev for ev in range(ind.n) if int(ind.labels[ev])==_target(w)]
            ntg=len(targ); mp=max([len(inc.get(ev,[])) for ev in targ] or [0]); pb=_ceil_log2(mp) if mp>1 else 0
            slot_bits=_ceil_log2(w.k+1); tb=_ceil_log2(w.k) if w.k>1 else 0; ib=tb
            msgs=sum(len(inc.get(ev,[])) for ev in targ); stored=sum(min(cap,len(inc.get(ev,[]))) for ev in targ)
            arr=sum(_ceil_log2(len(inc.get(ev,[]))+1) for ev in targ if inc.get(ev))
            initb=ib+arr+sum(_ceil_log2(cap+1) for _ev in targ if cap>0)
            memb=ntg*cap*slot_bits+arr; commb=msgs*(tb+pb)
            collb=ntg*(_ceil_log2(ntg+1) if ntg>1 else 0)
            outb=ntg*(cap*slot_bits+(_ceil_log2(cap+1) if cap>0 else 0))+(_ceil_log2(ntg+1) if ntg>1 else 0)
            totalb=initb+memb+commb+collb+outb
            if ent.get('target_type')!=_target(w) or ent.get('stored_predecessor_slots_used')!=st['stored'] or ent.get('communication_messages')!=st['messages'] or ent.get('target_events_observed')!=st['targets']:
                errs.append('resource_fields:'+name)
            if ent.get('memory_bits_allocated')!=memb or ent.get('communication_bits')!=commb or ent.get('identity_bits_declaration')!=ib or ent.get('dropped_predecessor_messages')!=max(0,st['messages']-st['stored']):
                errs.append('resource_cost_fields:'+name)
            if (ent.get('initialization_bits'),ent.get('collector_aggregation_bits'),ent.get('observation_output_bits'),ent.get('synchronization_bits'),ent.get('total_charged_bits'),ent.get('max_ports_at_target_event'),ent.get('port_address_bits_per_message'))!=(initb,collb,outb,0,totalb,mp,pb):
                errs.append('resource_extended_cost_fields:'+name)
            if ent.get('protocol_kind')!='executable_event_driven_local_mailboxes' or ent.get('schedules_checked')!=2 or ent.get('schedule_invariant') is not True:
                errs.append('resource_protocol:'+name)
            if _norm(ent.get('observation_output')) != _norm([[int(x) for x in v] for v in view]): errs.append('resource_output:'+name)
    # executable protocol replays for chain/fork witnesses
    pr=g.get('same_language_pair_aab',{})
    for label in ('chain','fork'):
        rp=pr.get(label+'_protocol_replays',{})
        for cap in ('0','1','2'):
            e2=rp.get(cap,{})
            if e2.get('protocol_kind')!='executable_event_driven_local_mailboxes' or e2.get('schedules_checked')!=2 or e2.get('schedule_invariant') is not True:
                errs.append('protocol_replay:'+label+':'+cap)
    return not errs, {'errors':errs}

def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':bool(not ok),'reason':info.get('errors',[])[:2]})
    add('baseline_classes',lambda p:p['baseline_stage1_reproduction'].__setitem__('total_language_classes',3017))
    add('baseline_ok',lambda p:p['baseline_stage1_reproduction'].__setitem__('ok',False))
    add('domain_count',lambda p:p['domain'].__setitem__('total_domain_count',176))
    add('required_count',lambda p:p['domain']['required_language_controls']['aab'].__setitem__('realization_count',1))
    add('observer_full_classes',lambda p:p['observer_comparison']['observers']['full_language'].__setitem__('class_count',96))
    add('observer_local_classes',lambda p:p['observer_comparison']['observers']['local_cap2'].__setitem__('class_count',56))
    add('obstruction_false',lambda p:p['observer_comparison']['factoring_obstruction_checks']['same_language_pairs_with_different_log_derived_observation'].__setitem__('partial_prefix_last',1))
    add('local_split_count',lambda p:p['observer_comparison']['local_information_gain'].__setitem__('full_language_classes_split_by_local_cap2',0))
    add('cap1_equal_false',lambda p:p['observer_comparison']['local_information_gain']['same_language_pair_aab'].__setitem__('cap1_equal',False))
    add('cap2_equal_true',lambda p:p['observer_comparison']['local_information_gain']['same_language_pair_aab'].__setitem__('cap2_equal',True))
    add('threshold_cap1',lambda p:p['observer_comparison']['tight_resource_threshold'].__setitem__('threshold_cap_slots_per_target_event',1))
    add('silent_invariance_false',lambda p:p['silent_controls']['observer_invariance']['local_cap2'].__setitem__('all_silent_controls_equal',False))
    add('silent_props_fixed',lambda p:p['silent_controls']['property_variation_including_silent'].__setitem__('height',['2']))
    add('single_run_count',lambda p:p['single_run_inference']['aab']['aab'].__setitem__('possible_world_count',1))
    add('resource_stored_slots',lambda p:p['resource_accounting']['aab'][0].__setitem__('stored_predecessor_slots_used',99))
    add('resource_memory_bits',lambda p:p['resource_accounting']['aab'][0].__setitem__('memory_bits_allocated',999))
    add('single_run_fully_identifies',lambda p:p['single_run_inference']['aab']['aab'].__setitem__('fully_identifies',True))
    add('threshold_max_indegree',lambda p:p['observer_comparison']['tight_resource_threshold'].__setitem__('max_immediate_predecessors_per_event_in_domain',3))
    add('silent_serial_metadata',lambda p:p['silent_controls']['property_variation_including_silent'].__setitem__('serial',['True']))
    add('protocol_schedule_false',lambda p:p['observer_comparison']['local_information_gain']['same_language_pair_aab']['chain_protocol_replays']['2'].__setitem__('schedule_invariant',False))
    add('partition_member',lambda p:p['observer_comparison']['observers']['local_cap2']['equivalence_classes'][0]['members'].clear())
    add('forced_count',lambda p:p['observer_comparison']['observers']['full_language']['property_ambiguity']['height'].__setitem__('forced_classes',0))
    return {'count':len(tests),'all_rejected':all(t['rejected'] for t in tests),'tests':tests}
