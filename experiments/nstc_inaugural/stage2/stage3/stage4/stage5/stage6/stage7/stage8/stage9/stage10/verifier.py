"""Independent verifier for Stage-10 single-crash survivor lab."""
from __future__ import annotations
from collections import deque
from itertools import product
import copy, json
MAX_CAP=2; EDGES=[(0,1),(0,2),(1,0),(1,2),(2,0),(2,1)]
PINNED=[
 {'name':'empty_single_producer','roster':['P0'],'events':[]},
 {'name':'empty_all_two_producers','roster':['P0','P1'],'events':[]},
 {'name':'chain_with_empty_producer','roster':['P0','P1'],'events':[{'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P0#2','producer':'P0','seq':2,'past':['P0#1']}]},
 {'name':'fork_two_with_empty_third','roster':['P0','P1','P2'],'events':[{'origin':'P0#1','producer':'P0','seq':1,'past':[]},{'origin':'P1#1','producer':'P1','seq':1,'past':[]}]},
]
def _cl(n):
    if n<=1: return 0
    b=0; x=1
    while x<n: x<<=1; b+=1
    return b
def _build(p):
    roster=list(p['roster']); ev=[{'origin':e['origin'],'producer':e['producer'],'seq':int(e['seq']),'past':list(e['past'])} for e in p['events']]
    origins=[e['origin'] for e in ev]; past={e['origin']:set(e['past']) for e in ev}; ok=len(set(roster))==len(roster) and len(set(origins))==len(origins)
    by={r:[] for r in roster}
    for e in ev:
        if e['producer'] not in by or e['origin'] in e['past'] or any(x not in origins for x in e['past']): ok=False
        else: by[e['producer']].append(e)
    for r,es in by.items():
        es.sort(key=lambda x:x['seq'])
        if [e['seq'] for e in es]!=list(range(1,len(es)+1)): ok=False
        for i,a in enumerate(es):
            for b in es[i+1:]:
                if a['origin'] not in past[b['origin']]: ok=False
    for y,ps in past.items():
        for x in ps:
            if y in past[x] or not past[x].issubset(ps): ok=False
    allp=set().union(*past.values()) if past else set(); mx=sorted(o for o in origins if o not in allp)
    reps={r:(by[r][-1]['origin'] if by[r] else None) for r in roster}
    msgs=[{'kind':'record','origin':e['origin'],'past':sorted(e['past'])} for e in ev]+[{'kind':'closure','producer':r,'final':reps[r]} for r in roster]
    m=len(msgs); rep_idx=[i for i,x in enumerate(msgs) if x['kind']=='closure']; max_idx=[i for i,x in enumerate(msgs) if x['kind']=='record' and x['origin'] in mx]
    ess=sum(1<<i for i in rep_idx+max_idx); K=len(roster); me=max([e['seq'] for e in ev] or [0]); pid=_cl(K) if K>1 else 0; oid=pid+_cl(me+1); hdr=2*_cl(3)
    weights=[]
    for x in msgs:
        payload=(1+oid+len(x['past'])*oid) if x['kind']=='record' else (1+pid+1+oid)
        weights.append(hdr+payload)
    stop=[False]*(1<<m); out=[None]*(1<<m); cap=[None]*(1<<m); outok=[True]*(1<<m); char=[True]*(1<<m)
    for mask in range(1<<m):
        rec={}; rep={}
        for i,x in enumerate(msgs):
            if not (mask>>i)&1: continue
            if x['kind']=='record': rec[x['origin']]=set(x['past'])
            else: rep[x['producer']]=x['final']
        D=set(rec); P=set().union(*rec.values()) if rec else set(); allrep=all(r in rep for r in roster); finals=[f for r in roster if r in rep for f in [rep[r]] if f is not None]
        cond=allrep and all(f in D or f in P for f in finals); stop[mask]=cond
        if cond:
            ex=sorted(D-P); out[mask]=ex; cap[mask]=min(MAX_CAP,len(ex)); outok[mask]=(ex==mx and cap[mask]==min(MAX_CAP,len(mx)))
        char[mask]=(cond==(all((mask>>i)&1 for i in rep_idx) and all((mask>>i)&1 for i in max_idx)))
    return {'ok':ok,'mx':mx,'cap':min(MAX_CAP,len(mx)),'reps':reps,'msgs':msgs,'m':m,'ess':ess,'weights':weights,'stop':stop,'out':out,'cap_tab':cap,'outok':outok,'char':char,'assignments':list(product(range(8),repeat=m))}
def _edges(mask): return [EDGES[i] for i in range(6) if (mask>>i)&1]
def _wl(mask,src):
    h=1<<src; ch=True
    while ch:
        ch=False
        for u,v in _edges(mask):
            if (h>>u)&1 and not ((h>>v)&1): h|=1<<v; ch=True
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
def _indmask(mask,f):
    m=0
    for i,(u,v) in enumerate(EDGES):
        if (mask>>i)&1 and u!=f and v!=f: m|=1<<i
    return m
def _src_scc_active(mask,active):
    reach=[_wl(mask,s)&active for s in range(3)]; seen=set(); comps=[]
    for u in range(3):
        if not ((active>>u)&1) or u in seen: continue
        C=0
        for v in range(3):
            if ((active>>v)&1) and ((reach[u]>>v)&1) and ((reach[v]>>u)&1): C|=1<<v; seen.add(v)
        comps.append(C)
    src=[]
    for C in comps:
        inc=False
        for i,(u,v) in enumerate(EDGES):
            if (mask>>i)&1 and ((active>>u)&1) and ((active>>v)&1) and not ((C>>u)&1) and ((C>>v)&1): inc=True
        if not inc: src.append(C)
    return comps,src
def _sim_closure(mask, holders):
    h=holders
    while True:
        changed=False
        for u,v in _edges(mask):
            if (h>>u)&1 and not ((h>>v)&1):
                h|=1<<v; changed=True
        if not changed: return h
def _floyd_closure(fl, cut):
    fm=0
    for h in range(3):
        if (cut>>h)&1: fm|=fl[h]
    return fm
def _pre_states(ex,gm,ass):
    edges=_edges(gm); m=ex['m']; seen={tuple(ass):0}; q=deque([tuple(ass)])
    while q:
        st=q.popleft(); d0=seen[st]
        for i in range(m):
            hm=st[i]
            for u,v in edges:
                if (hm>>u)&1 and not ((hm>>v)&1):
                    ns=list(st); ns[i]=hm|(1<<v); ns=tuple(ns)
                    if ns not in seen: seen[ns]=d0+1; q.append(ns)
    return seen
_REF_CACHE={}
def independent_reference(pkg):
    key=json.dumps([[e['name'],e['roster'],e['events']] for e in pkg['executions']],sort_keys=True)
    if key in _REF_CACHE: return _REF_CACHE[key]
    pins=[(e['name']==p['name'] and e['roster']==p['roster'] and e['events']==p['events']) for e,p in zip(pkg['executions'],PINNED)]
    tabs=[_build(p) for p in PINNED]
    for e,t in zip(pkg['executions'],tabs): t['name']=e['name']
    flds=['assignments','certified_observers_0','certified_observers_1','certified_observers_2','all_certified','some_certified','none_certified','source_condition_assignments','source_condition_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches','stabilization_mismatches','suffix_transfers','suffix_bits','prefix_transfers','prefix_bits','total_transfers','total_bits']
    per_graph=[]
    per_exec=[]
    for e,t in zip(pkg['executions'],tabs):
        pe={'name':e['name'],'message_count':t['m'],'assignments_per_graph':8**t['m']}
        for k in flds: pe[k]=0
        for f in range(3): pe['failed_%d'%f]={k:0 for k in ['assignments','all_survivors_certified','some_survivors_certified','none_survivors_certified','source_condition_assignments','source_condition_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches','stabilization_mismatches','suffix_transfers','suffix_bits']}
        per_exec.append(pe)
    total_cases=timezero=tm=no_all=no_some=0; no_obs=[0,0,0]; no_trans=no_bits=0; univ_count=0; univ_mis=0; no_cases=0
    for gm in range(64):
        lr=[_wl(gm,s) for s in range(3)]
        deld=[]
        for f in range(3):
            active=7&~(1<<f); im=_indmask(gm,f); ir=[_wl(im,s)&active for s in range(3)]; comps,src=_src_scc_active(im,active); deld.append((active,ir,src))
        del_sim=[]; del_exp=[]
        for f in range(3):
            active=deld[f][0]; im=_indmask(gm,f); fl=_floyd(im)
            del_sim.append([_sim_closure(im, msk & active) for msk in range(8)])
            del_exp.append([_floyd_closure(fl, msk & active) for msk in range(8)])
        pg={'graph_mask':gm,'edges':[list(e) for e in _edges(gm)],'failed':{str(f):{k:0 for k in ['assignments','all_survivors_certified','some_survivors_certified','none_survivors_certified','source_condition_assignments','source_condition_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches','stabilization_mismatches','suffix_transfers','suffix_bits']} for f in range(3)}}
        for k in flds: pg[k]=0
        for ei,ex in enumerate(tabs):
            pe=per_exec[ei]; m=ex['m']; stop=ex['stop']; outok=ex['outok']; ch=ex['char']; ess=ex['ess']; wts=ex['weights']
            full_final=[0]*8
            for msk in range(8):
                fm=0
                for h in range(3):
                    if (msk>>h)&1: fm|=lr[h]
                full_final[msk]=fm
            fb_all=[]
            for f in range(3):
                active,ir,src=deld[f]; arr=[0]*8
                for msk in range(8):
                    cut=msk&active; fm=0
                    for h in range(3):
                        if (cut>>h)&1: fm|=ir[h]
                    arr[msk]=fm
                fb_all.append(arr)
            for ass in ex['assignments']:
                # no crash
                ev=[0,0,0]; nc=True; tr=0; bits=0
                for i,msk in enumerate(ass):
                    fm=full_final[msk]; b=1<<i
                    if fm&1: ev[0]|=b
                    if fm&2: ev[1]|=b
                    if fm&4: ev[2]|=b
                    add=bin(fm).count('1')-bin(msk).count('1'); tr+=add; bits+=add*wts[i]
                    if (ess>>i)&1:
                        for C in _src_scc_active(gm,7)[1]:
                            if (msk&C)==0: nc=False
                s0,s1,s2=stop[ev[0]],stop[ev[1]],stop[ev[2]]; allc=int(s0 and s1 and s2); some=int(s0 or s1 or s2)
                no_cases+=1; no_all+=allc; no_some+=some; no_obs[0]+=int(s0); no_obs[1]+=int(s1); no_obs[2]+=int(s2); no_trans+=tr; no_bits+=bits
                pg['assignments']+=1; pe['assignments']+=1
                for target in (pg,pe):
                    target['suffix_transfers']+=tr; target['suffix_bits']+=bits; target['total_transfers']+=tr; target['total_bits']+=bits
                    for j,s in enumerate((s0,s1,s2)): target['certified_observers_%d'%j]+=int(s)
                    target['all_certified']+=allc; target['some_certified']+=some; target['none_certified']+=int(not some)
                univ=bool(allc); conj=bool(nc)
                for f in range(3):
                    active,ir,src=deld[f]; fb=fb_all[f]; sf=del_sim[f]; ef=del_exp[f]; fev=[0,0,0]; sc=True; sft=0; sfb=0; stab=0
                    for i,msk in enumerate(ass):
                        cut=msk&active; fm=sf[msk]
                        if fm != ef[msk] or fb[msk] != ef[msk]: stab=1
                        b=1<<i
                        if fm&1: fev[0]|=b
                        if fm&2: fev[1]|=b
                        if fm&4: fev[2]|=b
                        add=bin(fm).count('1')-bin(cut).count('1'); sft+=add; sfb+=add*wts[i]
                        if (ess>>i)&1:
                            for C in src:
                                if (cut&C)==0: sc=False
                    surv=[v for v in range(3) if v!=f]; certs=[stop[fev[v]] for v in surv]; alls=all(certs); somes=any(certs)
                    unsafe=int(any(stop[fev[v]] and not outok[fev[v]] for v in surv)); outs=[(ex['out'][fev[v]],ex['cap_tab'][fev[v]]) for v in surv if stop[fev[v]]]
                    agr=int(len(set(map(str,outs)))>1); chf=int(any(not ch[fev[v]] for v in surv)); scf=int(alls!=sc)
                    timezero+=1; tm+=scf+unsafe+agr+chf+stab
                    if not alls: univ=False
                    if not sc: conj=False
                    for target in (pg['failed'][str(f)],pe['failed_%d'%f]):
                        target['assignments']+=1; target['all_survivors_certified']+=int(alls); target['some_survivors_certified']+=int(somes); target['none_survivors_certified']+=int(not somes); target['source_condition_assignments']+=int(sc); target['source_condition_mismatches']+=scf; target['safety_mismatches']+=unsafe; target['agreement_mismatches']+=agr; target['characterization_mismatches']+=chf; target['stabilization_mismatches']+=stab; target['suffix_transfers']+=sft; target['suffix_bits']+=sfb
                if univ: univ_count+=1
                if univ != conj: univ_mis+=1
        per_graph.append(pg)
    # precrash states independent
    pre={}
    for ei in (0,1):
        ex=tabs[ei]; tot_dist=tot_inst=mis=cost_mis=uni_mis=0; safety_mis=agree_mis=char_mis=stab_mis=0; pre_t=suf_t=tot_t=tot_b=0; gm_rows=[]
        for gm in range(64):
            lr=[_wl(gm,s) for s in range(3)]
            deld=[]
            for f in range(3):
                active=7&~(1<<f); im=_indmask(gm,f); ir=[_wl(im,s)&active for s in range(3)]; src=_src_scc_active(im,active)[1]; deld.append((active,ir,src))
            del_sim=[]; del_exp=[]
            for f in range(3):
                active=deld[f][0]; im=_indmask(gm,f); fl=_floyd(im)
                del_sim.append([_sim_closure(im, msk & active) for msk in range(8)])
                del_exp.append([_floyd_closure(fl, msk & active) for msk in range(8)])
            union=set(); uni_assign=0
            for ass in ex['assignments']:
                states=_pre_states(ex,gm,ass); union|=set(states); all_cert=True; tz=True
                for st,dist in states.items():
                    for f in range(3):
                        active,ir,src=deld[f]; cut=[mk&active for mk in st]; sf=del_sim[f]; ef=del_exp[f]; fev=[0,0,0]; sc=True; sfx_t=sfx_b=0; final=[]; stab_st=0
                        for i,mk in enumerate(cut):
                            fm=sf[st[i]]
                            if fm != ef[st[i]]: stab_st=1
                            final.append(fm); b=1<<i
                            if fm&1: fev[0]|=b
                            if fm&2: fev[1]|=b
                            if fm&4: fev[2]|=b
                            add=bin(fm).count('1')-bin(mk).count('1'); sfx_t+=add; sfx_b+=add*ex['weights'][i]
                            if (ex['ess']>>i)&1:
                                for C in src:
                                    if (mk&C)==0: sc=False
                        surv=[v for v in range(3) if v!=f]; certs=[ex['stop'][fev[v]] for v in surv]; alls=all(certs); scf=int(alls!=sc); unsafe=int(any(ex['stop'][fev[v]] and not ex['outok'][fev[v]] for v in surv)); outs=[(ex['out'][fev[v]],ex['cap_tab'][fev[v]]) for v in surv if ex['stop'][fev[v]]]; agree=int(len(set(map(str,outs)))>1); charf=int(any(not ex['char'][fev[v]] for v in surv)); safety_mis+=unsafe; agree_mis+=agree; char_mis+=charf; stab_mis+=stab_st; mis+=scf+unsafe+agree+charf+stab_st
                        pre_ti=sum(bin(st[i]).count('1')-bin(ass[i]).count('1') for i in range(ex['m'])); suf_ti=sum(bin(final[i]).count('1')-bin(cut[i]).count('1') for i in range(ex['m']))
                        pre_bi=sum((bin(st[i]).count('1')-bin(ass[i]).count('1'))*ex['weights'][i] for i in range(ex['m'])); suf_bi=sum((bin(final[i]).count('1')-bin(cut[i]).count('1'))*ex['weights'][i] for i in range(ex['m']))
                        # BFS shortest prefix transfer distance equals card-growth identity; suffix identity and additive total formula independently checked
                        if pre_ti!=dist or suf_ti!=sfx_t or pre_bi!=sum((bin(st[i]).count('1')-bin(ass[i]).count('1'))*ex['weights'][i] for i in range(ex['m'])) or suf_bi!=sum(bin(final[i]).count('1')*ex['weights'][i] for i in range(ex['m']))-sum(bin(cut[i]).count('1')*ex['weights'][i] for i in range(ex['m'])):
                            cost_mis+=1
                        pre_t+=pre_ti; suf_t+=suf_ti; tot_t+=pre_ti+suf_ti; tot_b+=pre_bi+suf_bi
                        tot_inst+=1
                        if not alls: all_cert=False
                        if st==tuple(ass) and not sc: tz=False
                if all_cert!=tz: uni_mis+=1
                uni_assign+=int(all_cert)
            tot_dist+=len(union); gm_rows.append({'graph_mask':gm,'distinct_reachable_states':len(union),'states':[list(s) for s in sorted(union)],'per_assign_universal_certified_assignments':uni_assign})
        pre[ex['name']]={'execution':ex['name'],'graphs':64,'total_distinct_graph_states':tot_dist,'total_instances_state_crash':tot_inst,'mismatches':mis,'universal_vs_timezero_mismatches':uni_mis,'cost_mismatches':cost_mis,'safety_mismatches':safety_mis,'agreement_mismatches':agree_mis,'characterization_mismatches':char_mis,'stabilization_mismatches':stab_mis,'prefix_transfers_total':pre_t,'suffix_transfers_total':suf_t,'total_transfers_total':tot_t,'total_bits_total':tot_b,'per_graph':gm_rows}
    summary={'execution_count':4,'graph_count':64,'expected_timezero_cases':64*sum(8**t['m'] for t in tabs)*3,'no_crash_cases':no_cases,'no_crash_all_certified':no_all,'no_crash_some_certified':no_some,'no_crash_certified_observers':no_obs,'no_crash_transfers':no_trans,'no_crash_bits':no_bits,'timezero_cases':timezero,'all_survivors_certified_total':sum(g['failed'][str(f)]['all_survivors_certified'] for g in per_graph for f in range(3)),'some_survivors_certified_total':sum(g['failed'][str(f)]['some_survivors_certified'] for g in per_graph for f in range(3)),'source_condition_assignments_total':sum(g['failed'][str(f)]['source_condition_assignments'] for g in per_graph for f in range(3)),'source_condition_mismatches':sum(g['failed'][str(f)]['source_condition_mismatches'] for g in per_graph for f in range(3)),'safety_mismatches':sum(g['failed'][str(f)]['safety_mismatches'] for g in per_graph for f in range(3)),'agreement_mismatches':sum(g['failed'][str(f)]['agreement_mismatches'] for g in per_graph for f in range(3)),'characterization_mismatches':sum(g['failed'][str(f)]['characterization_mismatches'] for g in per_graph for f in range(3)),'stabilization_mismatches':sum(g['failed'][str(f)]['stabilization_mismatches'] for g in per_graph for f in range(3)),'suffix_transfers_total':sum(g['failed'][str(f)]['suffix_transfers'] for g in per_graph for f in range(3)),'suffix_bits_total':sum(g['failed'][str(f)]['suffix_bits'] for g in per_graph for f in range(3)),'universal_assignments':univ_count,'universal_conjecture_mismatches':univ_mis,'precrash_distinct_graph_states':{k:v['total_distinct_graph_states'] for k,v in pre.items()},'precrash_instances_state_crash':{k:v['total_instances_state_crash'] for k,v in pre.items()},'precrash_mismatches':sum(v['mismatches'] for v in pre.values()),'precrash_universal_vs_timezero_mismatches':sum(v['universal_vs_timezero_mismatches'] for v in pre.values()),'precrash_cost_mismatches':sum(v['cost_mismatches'] for v in pre.values()),'precrash_safety_mismatches':sum(v['safety_mismatches'] for v in pre.values()),'precrash_agreement_mismatches':sum(v['agreement_mismatches'] for v in pre.values()),'precrash_characterization_mismatches':sum(v['characterization_mismatches'] for v in pre.values()),'precrash_stabilization_mismatches':sum(v['stabilization_mismatches'] for v in pre.values()),'precrash_prefix_transfers_total':sum(v['prefix_transfers_total'] for v in pre.values()),'precrash_suffix_transfers_total':sum(v['suffix_transfers_total'] for v in pre.values()),'precrash_total_transfers_total':sum(v['total_transfers_total'] for v in pre.values()),'precrash_total_bits_total':sum(v['total_bits_total'] for v in pre.values()),'total_mismatches':tm+univ_mis+sum(v['mismatches']+v['universal_vs_timezero_mismatches']+v['cost_mismatches'] for v in pre.values())}
    res={'tabs':tabs,'pins':pins,'per_graph':per_graph,'per_exec':per_exec,'pre':pre,'summary':summary}
    _REF_CACHE[key]=res; return res
def _expected_witnesses(tabs):
    ex=tabs[0]; gm=9; f=1; active=7&~(1<<f); im=_indmask(gm,f); ir=[_wl(im,s)&active for s in range(3)]
    src=_src_scc_active(im,active)[1]; edges=[list(e) for e in _edges(gm)]; ess=ex['ess']
    out={}
    for name,pre,prefix_t in [('crash_before_onward_delivery',[3],1),('crash_after_onward_delivery',[7],2),('crash_timezero_observer1',[1],0)]:
        cut=[mk&active for mk in pre]; fev=[0,0,0]; source_ok=True; suffix_t=0; suffix_b=0
        for i,mk in enumerate(cut):
            fm=0
            for h in range(3):
                if (mk>>h)&1: fm|=ir[h]
            b=1<<i
            if fm&1: fev[0]|=b
            if fm&2: fev[1]|=b
            if fm&4: fev[2]|=b
            add=bin(fm).count('1')-bin(mk).count('1'); suffix_t+=add; suffix_b+=add*ex['weights'][i]
            if (ess>>i)&1:
                for C in src:
                    if (mk&C)==0: source_ok=False
        surv=[v for v in range(3) if v!=f]; certs=[ex['stop'][fev[v]] for v in surv]
        pb=prefix_t*ex['weights'][0]
        out[name]={'name':name,'graph_mask':gm,'edges':edges,'failed_observer':f,'pre_crash_holder_masks':pre,'survivors_cut_holder_masks':cut,'survivor_reachable_masks':ir,'source_scc_masks':src,'source_condition_at_cut':source_ok,'survivors':surv,'survivor_certified':certs,'all_survivors_certified':all(certs),'suffix_transfers':suffix_t,'suffix_bits':suffix_b,'prefix_transfers':prefix_t,'prefix_bits':pb,'total_transfers':prefix_t+suffix_t,'total_bits':pb+suffix_b}
    return out

def verify_package(pkg):
    errs=[]
    if pkg.get('ok') is not True or pkg.get('stage')!=10: errs.append('header')
    ents=pkg.get('executions',[])
    if len(ents)!=4: errs.append('exec_count')
    if len(ents)==4:
        for e,p in zip(ents,PINNED):
            if e.get('name')!=p['name'] or e.get('roster')!=p['roster'] or e.get('events')!=p['events']: errs.append('pinned_input:'+p['name'])
    if errs: return False, {'errors':errs}
    ref=independent_reference(pkg)
    for e,t in zip(ents,ref['tabs']):
        if e.get('messages')!=t['msgs'] or e.get('message_count')!=t['m'] or e.get('essential_mask')!=t['ess'] or e.get('msg_transfer_bits')!=t['weights']: errs.append('messages:'+e['name'])
        if e.get('reference_maximal_set')!=t['mx'] or e.get('reference_capped')!=t['cap'] or e.get('closure_reports')!=t['reps']: errs.append('ref:'+e['name'])
    if len(pkg.get('per_graph',[]))!=64 or len(pkg.get('per_execution',[]))!=4: errs.append('table_len')
    for i,(g,rg) in enumerate(zip(pkg.get('per_graph',[]),ref['per_graph'])):
        for k in ['assignments','suffix_transfers','suffix_bits','total_transfers','total_bits','all_certified','some_certified','none_certified','certified_observers_0','certified_observers_1','certified_observers_2']:
            if g.get(k)!=rg.get(k): errs.append('graph:%d:%s'%(i,k))
        for f in range(3):
            for k,vv in rg['failed'][str(f)].items():
                if g.get('failed',{}).get(str(f),{}).get(k)!=vv: errs.append('graph_failed:%d:%d:%s'%(i,f,k))
    for i,(e,re_) in enumerate(zip(pkg.get('per_execution',[]),ref['per_exec'])):
        for k in ['name','message_count','assignments_per_graph','assignments','suffix_transfers','suffix_bits','total_transfers','total_bits','all_certified','some_certified','none_certified','certified_observers_0','certified_observers_1','certified_observers_2']:
            if e.get(k)!=re_.get(k): errs.append('exec:%d:%s'%(i,k))
        for f in range(3):
            for k,vv in re_['failed_%d'%f].items():
                if e.get('failed_%d'%f,{}).get(k)!=vv: errs.append('exec_failed:%d:%d:%s'%(i,f,k))
    for k,v in ref['summary'].items():
        if pkg.get('summary',{}).get(k)!=v: errs.append('summary:'+k)
    # precrash compare counts/costs/per_graph states summary
    for name,rv in ref['pre'].items():
        pv=pkg.get('pre_crash_reachable_states',{}).get(name,{})
        for k in ['total_distinct_graph_states','total_instances_state_crash','mismatches','universal_vs_timezero_mismatches','cost_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches','stabilization_mismatches','prefix_transfers_total','suffix_transfers_total','total_transfers_total','total_bits_total']:
            if pv.get(k)!=rv.get(k): errs.append('precrash:%s:%s'%(name,k))
        if len(pv.get('per_graph',[]))!=64: errs.append('precrash_graphs:'+name)
        else:
            for gi,(gp,gr) in enumerate(zip(pv['per_graph'],rv['per_graph'])):
                for k in ['graph_mask','distinct_reachable_states','states','per_assign_universal_certified_assignments']:
                    if gp.get(k)!=gr.get(k): errs.append('precrash_per_graph:%s:%d:%s'%(name,gi,k))
    w=pkg.get('witnesses',{}); ew=_expected_witnesses(ref['tabs'])
    for name,exp in ew.items():
        ww=w.get(name,{})
        for k,v in exp.items():
            if ww.get(k)!=v: errs.append('witness:%s:%s'%(name,k))
    return not errs, {'errors':errs}
def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn,must_contain=None):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); er=info.get('errors',[])
        good=(not ok) and (must_contain is None or any(must_contain in e for e in er))
        tests.append({'mutation':name,'rejected':good,'reason':er[:2]})
    def pg(i): return lambda p:p['per_graph'][i]
    def pe(i): return lambda p:p['per_execution'][i]
    add('header',lambda p:p.__setitem__('ok',False))
    add('exec_name',lambda p:p['executions'][0].__setitem__('name','WRONG'))
    add('summary_timezero',lambda p:p['summary'].__setitem__('timezero_cases',0))
    add('summary_all_surv',lambda p:p['summary'].__setitem__('all_survivors_certified_total',0))
    add('summary_univ',lambda p:p['summary'].__setitem__('universal_assignments',0))
    add('summary_costs',lambda p:p['summary'].__setitem__('suffix_bits_total',0))
    add('summary_stabilization',lambda p:p['summary'].__setitem__('stabilization_mismatches',1))
    add('graph_assign',lambda p:pg(0)(p).__setitem__('assignments',0))
    add('graph_failed',lambda p:pg(5)(p)['failed']['0'].__setitem__('all_survivors_certified',pg(5)(p)['failed']['0']['all_survivors_certified']+1))
    add('exec_failed',lambda p:pe(2)(p)['failed_1'].__setitem__('suffix_transfers',pe(2)(p)['failed_1']['suffix_transfers']+1))
    add('precrash_states',lambda p:p['pre_crash_reachable_states']['empty_single_producer'].__setitem__('total_distinct_graph_states',0))
    add('precrash_cost',lambda p:p['pre_crash_reachable_states']['empty_all_two_producers'].__setitem__('total_bits_total',0))
    add('precrash_per_graph_states',lambda p:p['pre_crash_reachable_states']['empty_single_producer']['per_graph'][0].__setitem__('states',[]))
    add('precrash_per_assign',lambda p:p['pre_crash_reachable_states']['empty_all_two_producers']['per_graph'][0].__setitem__('per_assign_universal_certified_assignments',0))
    add('summary_conj_mismatch',lambda p:p['summary'].__setitem__('universal_conjecture_mismatches',1))
    add('witness_before',lambda p:p['witnesses']['crash_before_onward_delivery'].__setitem__('all_survivors_certified',True))
    add('witness_after',lambda p:p['witnesses']['crash_after_onward_delivery'].__setitem__('all_survivors_certified',False))
    add('witness_zero',lambda p:p['witnesses']['crash_timezero_observer1'].__setitem__('source_condition_at_cut',True))
    add('witness_mask',lambda p:p['witnesses']['crash_after_onward_delivery'].__setitem__('pre_crash_holder_masks',[3]))
    add('witness_topology_edges',lambda p:p['witnesses']['crash_after_onward_delivery']['edges'].__setitem__(0,[1,0]))
    add('witness_topology_reach',lambda p:p['witnesses']['crash_after_onward_delivery']['survivor_reachable_masks'].__setitem__(2,5))
    add('witness_source_scc',lambda p:p['witnesses']['crash_before_onward_delivery']['source_scc_masks'].__setitem__(1,2))
    add('witness_holdings_cut',lambda p:p['witnesses']['crash_after_onward_delivery']['survivors_cut_holder_masks'].__setitem__(0,1))
    add('witness_timing_failed',lambda p:p['witnesses']['crash_before_onward_delivery'].__setitem__('failed_observer',2))
    add('witness_cost_prefix',lambda p:p['witnesses']['crash_before_onward_delivery'].__setitem__('prefix_transfers',0))
    add('witness_cost_suffix',lambda p:p['witnesses']['crash_after_onward_delivery'].__setitem__('suffix_transfers',1))
    add('witness_cost_bits',lambda p:p['witnesses']['crash_after_onward_delivery'].__setitem__('total_bits',1))
    add('witness_survivor_cert',lambda p:p['witnesses']['crash_after_onward_delivery'].__setitem__('survivor_certified',[True,False]))
    add('ref_set',lambda p:next(e for e in p['executions'] if e['name']=='fork_two_with_empty_third')['reference_maximal_set'].pop())
    add('essential',lambda p:p['executions'][0].__setitem__('essential_mask',0))
    add('messages_payload',lambda p:next(m for m in p['executions'][2]['messages'] if m['kind']=='record' and m['origin']=='P0#2').__setitem__('past',[]))
    def subst(p):
        e=p['executions'][0]; d=p['executions'][1]
        for k in ['roster','events','messages','message_count','essential_mask','msg_transfer_bits','reference_maximal_set','reference_capped','closure_reports']: e[k]=copy.deepcopy(d[k])
    add('internally_consistent_input_substitution',subst,must_contain='pinned_input')
    add('swap_execs',lambda p:p['executions'].__setitem__(slice(0,2),list(reversed(p['executions'][0:2]))))
    return {'count':len(tests),'all_rejected':all(t['rejected'] for t in tests),'tests':tests}
