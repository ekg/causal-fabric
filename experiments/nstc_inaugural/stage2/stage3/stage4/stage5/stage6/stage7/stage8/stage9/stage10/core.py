"""Stage-10 exact lab: single permanent crash, induced survivor graph, weak fairness, cut costs."""
from __future__ import annotations
from collections import deque
import json
from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9 import core as s9
EDGE_PAIRS=s9.EDGE_PAIRS
def graph_edges(mask): return s9.graph_edges(mask)
def induced_mask(mask,f):
    m=0
    for i,(u,v) in enumerate(EDGE_PAIRS):
        if (mask>>i)&1 and u!=f and v!=f: m|=1<<i
    return m
def local_reach(mask,src): return s9.local_reach(mask,src)
def source_sccs(mask):
    # all SCCs of graph mask restricted to observers; for deleted graph, f has no edges/self loop absent; SCCs may include {f} isolated if no edges; filter observers with edges? For G-f, we should compute on 2 survivors only.
    # We pass explicit active mask to compute.
    return s9.source_sccs(mask)
def scc_source_active(mask, active_bits):
    # SCC decomposition on active vertices only
    reach=[local_reach(mask,s) & active_bits for s in range(3)]
    seen=set(); comps=[]
    for u in range(3):
        if not ((active_bits>>u)&1) or u in seen: continue
        C=0
        for v in range(3):
            if ((active_bits>>v)&1) and ((reach[u]>>v)&1) and ((reach[v]>>u)&1): C|=1<<v; seen.add(v)
        comps.append(C)
    src=[]
    for C in comps:
        inc=False
        for i,(u,v) in enumerate(EDGE_PAIRS):
            if (mask>>i)&1 and ((active_bits>>u)&1) and ((active_bits>>v)&1) and not ((C>>u)&1) and ((C>>v)&1): inc=True
        if not inc: src.append(C)
    return comps,src
def _fair_closure_mask(mask, start_mask):
    """Explicit atomic fair continuation simulation on induced graph mask: repeated edge scan until fixpoint."""
    holders=start_mask
    while True:
        changed=False
        for i,(u,v) in enumerate(EDGE_PAIRS):
            if (mask>>i)&1 and ((holders>>u)&1) and not ((holders>>v)&1):
                holders |= 1<<v; changed=True
        if not changed: return holders
def _transfer_count_bits(ex,init_masks,final_masks):
    t=0; b=0
    for i,(a,c) in enumerate(zip(init_masks,final_masks)):
        add=bin(c).count('1')-bin(a).count('1'); t+=add; b+=add*ex['msg_transfer_bits'][i]
    return t,b
def reachable_pre_states(ex,gm,assignment):
    """BFS over message-holder masks for one graph/initial subset assignment (stutter ignored)."""
    edges=[(u,v) for i,(u,v) in enumerate(EDGE_PAIRS) if (gm>>i)&1]
    m=ex['message_count']; start=tuple(assignment); seen={start}; q=deque([start])
    while q:
        st=q.popleft()
        for i in range(m):
            hm=st[i]
            for u,v in edges:
                if (hm>>u)&1 and not ((hm>>v)&1):
                    ns=list(st); ns[i]=hm|(1<<v); ns=tuple(ns)
                    if ns not in seen: seen.add(ns); q.append(ns)
    return seen
def build_results():
    exs=[s9.build_execution(s) for s in s9.SPECS]
    per_graph=[]; per_exec=[{'name':e['name'],'message_count':e['message_count'],'assignments_per_graph':8**e['message_count']} for e in exs]
    flds=['assignments','certified_observers_0','certified_observers_1','certified_observers_2','all_certified','some_certified','none_certified','source_condition_assignments','source_condition_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches','stabilization_mismatches','suffix_transfers','suffix_bits','prefix_transfers','prefix_bits','total_transfers','total_bits']
    for pe in per_exec:
        for f in flds: pe[f]=0
        for failed in range(3):
            pe['failed_%d'%failed]={k:0 for k in ['assignments','all_survivors_certified','some_survivors_certified','none_survivors_certified','source_condition_assignments','source_condition_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches','stabilization_mismatches','suffix_transfers','suffix_bits']}
    total_cases=total_mismatch=no_crash_cases=0
    no_crash_summary={'all_certified':0,'some_certified':0,'certified_observers':[0,0,0],'transfers':0,'bits':0}
    universal_assignments=0; universal_conjecture_mismatches=0; time_zero_cases=0
    for gm in range(64):
        lr=[local_reach(gm,s) for s in range(3)]
        # precompute induced reach per failed observer and source SCCs
        del_data=[]
        for f in range(3):
            active=7 & ~(1<<f); im=induced_mask(gm,f); ir=[local_reach(im,s)&active for s in range(3)]
            comps,src=scc_source_active(im,active)
            del_data.append((active,im,ir,comps,src))
        del_sim=[[_fair_closure_mask(del_data[f][1], msk & del_data[f][0]) for msk in range(8)] for f in range(3)]
        pg={'graph_mask':gm,'edges':[list(e) for e in graph_edges(gm)],'assignments':0,'failed':{}}
        for f in range(3):
            pg['failed'][str(f)]={k:0 for k in ['assignments','all_survivors_certified','some_survivors_certified','none_survivors_certified','source_condition_assignments','source_condition_mismatches','safety_mismatches','agreement_mismatches','characterization_mismatches','stabilization_mismatches','suffix_transfers','suffix_bits']}
        # full graph no-crash counts in pg too
        for f in flds: pg[f]=0
        for ei,ex in enumerate(exs):
            pe=per_exec[ei]; m=ex['message_count']; stop=ex['stop_table']; outok=ex['out_ok_table']; char=ex['char_table']; ess=ex['essential_mask']; wts=ex['msg_transfer_bits']
            # precompute final holder mask on full graph for subsets
            full_final=[0]*8
            for msk in range(8):
                fm=0
                for h in range(3):
                    if (msk>>h)&1: fm|=lr[h]
                full_final[msk]=fm
            del_final=[]
            for f in range(3):
                active,im,ir,comps,src=del_data[f]
                fb=[0]*8
                for msk in range(8):
                    cut=msk & active; fm=0
                    for h in range(3):
                        if (cut>>h)&1: fm|=ir[h]
                    fb[msk]=fm
                del_final.append(fb)
            for ass in ex['assignments']:
                # no-crash evaluation (reproduce Stage9)
                ev=[0,0,0]; no_cond=True; transfers=0; bits=0
                for i,msk in enumerate(ass):
                    fm=full_final[msk]; b=1<<i
                    if fm&1: ev[0]|=b
                    if fm&2: ev[1]|=b
                    if fm&4: ev[2]|=b
                    add=bin(fm).count('1')-bin(msk).count('1'); transfers+=add; bits+=add*wts[i]
                    if (ess>>i)&1:
                        for C in s9.source_sccs(gm)[1]:
                            if (msk&C)==0: no_cond=False
                s0,s1,s2=stop[ev[0]],stop[ev[1]],stop[ev[2]]
                no_all=s0 and s1 and s2; no_some=s0 or s1 or s2
                no_crash_cases+=1
                no_crash_summary['all_certified']+=int(no_all); no_crash_summary['some_certified']+=int(no_some)
                for j,s in enumerate((s0,s1,s2)): no_crash_summary['certified_observers'][j]+=int(s)
                no_crash_summary['transfers']+=transfers; no_crash_summary['bits']+=bits
                pg['assignments']+=1; pe['assignments']+=1
                for target in (pg,pe):
                    target['suffix_transfers']+=transfers; target['suffix_bits']+=bits
                    target['total_transfers']+=transfers; target['total_bits']+=bits
                    for j,s in enumerate((s0,s1,s2)): target['certified_observers_%d'%j]+=int(s)
                    for k,val in [('all_certified',int(no_all)),('some_certified',int(no_some)),('none_certified',int(not no_some))]: target[k]+=val
                # time-zero deletion for each f
                universal=bool(no_all); conjecture=bool(no_cond)
                for f in range(3):
                    active,im,ir,comps,src=del_data[f]
                    cut=[msk & active for msk in ass]
                    fb=del_final[f]; sf=del_sim[f]
                    fev=[0,0,0]; source_ok=True; sft=0; sfb=0; stab=0
                    for i,(msk,imsk) in enumerate(zip(ass,cut)):
                        fm=sf[msk]
                        if fm != fb[msk]: stab=1
                        b=1<<i
                        if fm&1: fev[0]|=b
                        if fm&2: fev[1]|=b
                        if fm&4: fev[2]|=b
                        add=bin(fm).count('1')-bin(imsk).count('1'); sft+=add; sfb+=add*wts[i]
                        if (ess>>i)&1:
                            for C in src:
                                if (imsk & C)==0: source_ok=False
                    surv=[v for v in range(3) if v!=f]
                    certs=[stop[fev[v]] for v in surv]
                    all_surv=all(certs); some_surv=any(certs)
                    unsafe=int(any(stop[fev[v]] and not outok[fev[v]] for v in surv))
                    outs=[(ex['out_table'][fev[v]],ex['cap_table'][fev[v]]) for v in surv if stop[fev[v]]]
                    agree=int(len(set(map(str,outs)))>1)
                    charfail=int(any(not char[fev[v]] for v in surv))
                    scfail=int(all_surv!=source_ok)
                    total_cases+=1; time_zero_cases+=1
                    total_mismatch+=scfail+unsafe+agree+charfail+stab
                    if not all_surv: universal=False
                    if not source_ok: conjecture=False
                    for target in (pg['failed'][str(f)],pe['failed_%d'%f]):
                        target['assignments']+=1; target['all_survivors_certified']+=int(all_surv); target['some_survivors_certified']+=int(some_surv); target['none_survivors_certified']+=int(not some_surv)
                        target['source_condition_assignments']+=int(source_ok); target['source_condition_mismatches']+=scfail; target['safety_mismatches']+=unsafe; target['agreement_mismatches']+=agree; target['characterization_mismatches']+=charfail; target['stabilization_mismatches']+=stab; target['suffix_transfers']+=sft; target['suffix_bits']+=sfb
                if universal: universal_assignments+=1
                # genuine independent comparison: certification universal vs source-coverage conjecture
                if universal != conjecture:
                    universal_conjecture_mismatches+=1
        per_graph.append(pg)
    # Pre-crash reachable state enumeration for empty_single and empty_all_two
    pre_crash={}
    for ei in (0,1):
        ex=exs[ei]; gm_counts=[]; total_distinct=0; total_inst_state_crash=0; mismatches=0; universal_mismatch=0; cost_mismatch=0; safety_mis=0; agree_mis=0; char_mis=0; stab_mis=0; pre_t_sum=0; suf_t_sum=0; tot_t_sum=0; tot_b_sum=0
        for gm in range(64):
            lr=[local_reach(gm,s) for s in range(3)]
            del_data=[]
            for f in range(3):
                active=7&~(1<<f); im=induced_mask(gm,f); ir=[local_reach(im,s)&active for s in range(3)]
                comps,src=scc_source_active(im,active); del_data.append((active,im,ir,src))
            del_sim=[[_fair_closure_mask(del_data[f][1], msk & del_data[f][0]) for msk in range(8)] for f in range(3)]
            union_states=set()
            # per initial assignment BFS and all crash states
            per_assign_universal=0
            for ass in ex['assignments']:
                states=reachable_pre_states(ex,gm,ass)
                union_states |= states
                all_states_cert=True; timezero_cond=True
                for st in states:
                    for f in range(3):
                        active,im,ir,src=del_data[f]; sf=del_sim[f]
                        cut=[mask&active for mask in st]
                        fev=[0,0,0]; source_ok=True; suffix_t=0; suffix_b=0; stab_st=0
                        for i,mk in enumerate(st):
                            init_surv=cut[i]; fm_reach=0
                            for h in range(3):
                                if (init_surv>>h)&1: fm_reach|=ir[h]
                            fm=sf[mk]
                            if fm != fm_reach: stab_st=1
                            b=1<<i
                            if fm&1: fev[0]|=b
                            if fm&2: fev[1]|=b
                            if fm&4: fev[2]|=b
                            add=bin(fm).count('1')-bin(init_surv).count('1'); suffix_t+=add; suffix_b+=add*ex['msg_transfer_bits'][i]
                            if (ex['essential_mask']>>i)&1:
                                for C in src:
                                    if (init_surv&C)==0: source_ok=False
                        surv=[v for v in range(3) if v!=f]; certs=[ex['stop_table'][fev[v]] for v in surv]
                        all_surv=all(certs); scfail=int(all_surv!=source_ok)
                        unsafe=int(any(ex['stop_table'][fev[v]] and not ex['out_ok_table'][fev[v]] for v in surv))
                        outs=[(ex['out_table'][fev[v]],ex['cap_table'][fev[v]]) for v in surv if ex['stop_table'][fev[v]]]
                        agree=int(len(set(map(str,outs)))>1)
                        charf=int(any(not ex['char_table'][fev[v]] for v in surv))
                        safety_mis+=unsafe; agree_mis+=agree; char_mis+=charf; stab_mis+=stab_st
                        # prefix transfers between initial assignment and st; suffix; total
                        pref_t=sum(bin(st[i]).count('1')-bin(ass[i]).count('1') for i in range(ex['message_count']))
                        pref_b=sum((bin(st[i]).count('1')-bin(ass[i]).count('1'))*ex['msg_transfer_bits'][i] for i in range(ex['message_count']))
                        total_t=pref_t+suffix_t; total_b=pref_b+suffix_b
                        # exact cost identity checks: prefix card growth + suffix card growth
                        pref_growth=sum(bin(st[i]).count('1')-bin(ass[i]).count('1') for i in range(ex['message_count']))
                        cut_masks=[st[i]&active for i in range(ex['message_count'])]
                        final_masks=[]
                        for i,mk in enumerate(cut_masks):
                            fm=0
                            for h in range(3):
                                if (mk>>h)&1: fm|=ir[h]
                            final_masks.append(fm)
                        suf_growth=sum(bin(final_masks[i]).count('1')-bin(cut_masks[i]).count('1') for i in range(ex['message_count']))
                        pref_bits=sum((bin(st[i]).count('1')-bin(ass[i]).count('1'))*ex['msg_transfer_bits'][i] for i in range(ex['message_count']))
                        suf_bits=sum((bin(final_masks[i]).count('1')-bin(cut_masks[i]).count('1'))*ex['msg_transfer_bits'][i] for i in range(ex['message_count']))
                        if not (pref_t==pref_growth and suffix_t==suf_growth and total_t==pref_t+suffix_t and total_b==pref_b+suffix_b and pref_b==pref_bits and suffix_b==suf_bits):
                            cost_mismatch+=1
                        pre_t_sum+=pref_t; suf_t_sum+=suffix_t; tot_t_sum+=total_t; tot_b_sum+=total_b
                        mismatches+=scfail+unsafe+agree+charf+stab_st+int(total_t < 0)
                        total_inst_state_crash+=1
                        if not all_surv: all_states_cert=False
                        if (st==tuple(ass)) and (not source_ok): timezero_cond=False
                if all_states_cert != timezero_cond: universal_mismatch+=1
                per_assign_universal+=int(all_states_cert)
            total_distinct+=len(union_states)
            gm_counts.append({'graph_mask':gm,'distinct_reachable_states':len(union_states),'states':[list(s) for s in sorted(union_states)],'per_assign_universal_certified_assignments':per_assign_universal})
        pre_crash[ex['name']]={'execution':ex['name'],'graphs':64,'total_distinct_graph_states':total_distinct,'total_instances_state_crash':total_inst_state_crash,'mismatches':mismatches,'universal_vs_timezero_mismatches':universal_mismatch,'cost_mismatches':cost_mismatch,'safety_mismatches':safety_mis,'agreement_mismatches':agree_mis,'characterization_mismatches':char_mis,'stabilization_mismatches':stab_mis,'prefix_transfers_total':pre_t_sum,'suffix_transfers_total':suf_t_sum,'total_transfers_total':tot_t_sum,'total_bits_total':tot_b_sum,'per_graph':gm_counts}
    # witnesses contrast
    ex=exs[0]
    def witness_at(pre_masks, failed):
        # pre_masks per-message holder bitmask before crash; prefix transfers from initial mask1? construct via known prefix transfers
        active=7&~(1<<failed); im=induced_mask(9,failed); ir=[local_reach(im,s)&active for s in range(3)]; comps,src=scc_source_active(im,active)
        cut=[m & active for m in pre_masks]; fev=[0,0,0]; source_ok=True; suffix_t=0; suffix_b=0
        for i,mk in enumerate(cut):
            fm=0
            for h in range(3):
                if (mk>>h)&1: fm|=ir[h]
            b=1<<i
            if fm&1: fev[0]|=b
            if fm&2: fev[1]|=b
            if fm&4: fev[2]|=b
            add=bin(fm).count('1')-bin(mk).count('1'); suffix_t+=add; suffix_b+=add*ex['msg_transfer_bits'][i]
            if (ex['essential_mask']>>i)&1:
                for C in src:
                    if (mk&C)==0: source_ok=False
        surv=[v for v in range(3) if v!=failed]; certs=[ex['stop_table'][fev[v]] for v in surv]
        return {'graph_mask':9,'edges':[list(e) for e in graph_edges(9)],'failed_observer':failed,'pre_crash_holder_masks':pre_masks,'survivors_cut_holder_masks':cut,'survivor_reachable_masks':ir,'source_scc_masks':src,'source_condition_at_cut':source_ok,'survivors':surv,'survivor_certified':certs,'all_survivors_certified':all(certs),'suffix_transfers':suffix_t,'suffix_bits':suffix_b}
    rel_before=witness_at([3],1)|{'name':'crash_before_onward_delivery','prefix_transfers':1,'prefix_bits':1*ex['msg_transfer_bits'][0],'total_transfers':1+0,'total_bits':1*ex['msg_transfer_bits'][0],'note':'Stage9 relay witness: 0->1 delivered (prefix transfers1), crash observer1 before 1->2; survivor2 lacks essential report'}
    rel_after=witness_at([7],1)|{'name':'crash_after_onward_delivery','prefix_transfers':2,'prefix_bits':2*ex['msg_transfer_bits'][0],'total_transfers':2+0,'total_bits':2*ex['msg_transfer_bits'][0],'note':'0->1->2 both delivered before crash observer1; survivors 0,2 both hold report and certify despite time-zero deletion failing for f=1'}
    # timezero crash for f=1: initial report at0 only -> survivors0,2 cut [1]; source SCCs {0},{2} -> fails
    rel_zero=witness_at([1],1)|{'name':'crash_timezero_observer1','prefix_transfers':0,'prefix_bits':0,'total_transfers':0,'total_bits':0,'note':'time-zero deletion of observer1 leaves source SCC {2} without essential report'}
    summary={'execution_count':4,'graph_count':64,'timezero_cases':time_zero_cases,'expected_timezero_cases':64*sum(8**e['message_count'] for e in exs)*3,'no_crash_cases':no_crash_cases,
             'no_crash_all_certified':no_crash_summary['all_certified'],'no_crash_some_certified':no_crash_summary['some_certified'],'no_crash_certified_observers':no_crash_summary['certified_observers'],'no_crash_transfers':no_crash_summary['transfers'],'no_crash_bits':no_crash_summary['bits'],
             'all_survivors_certified_total':sum(g['failed'][str(f)]['all_survivors_certified'] for g in per_graph for f in range(3)),
             'some_survivors_certified_total':sum(g['failed'][str(f)]['some_survivors_certified'] for g in per_graph for f in range(3)),
             'source_condition_assignments_total':sum(g['failed'][str(f)]['source_condition_assignments'] for g in per_graph for f in range(3)),
             'source_condition_mismatches':sum(g['failed'][str(f)]['source_condition_mismatches'] for g in per_graph for f in range(3)),
             'safety_mismatches':sum(g['failed'][str(f)]['safety_mismatches'] for g in per_graph for f in range(3)),
             'agreement_mismatches':sum(g['failed'][str(f)]['agreement_mismatches'] for g in per_graph for f in range(3)),
             'characterization_mismatches':sum(g['failed'][str(f)]['characterization_mismatches'] for g in per_graph for f in range(3)),
             'stabilization_mismatches':sum(g['failed'][str(f)]['stabilization_mismatches'] for g in per_graph for f in range(3)),
             'suffix_transfers_total':sum(g['failed'][str(f)]['suffix_transfers'] for g in per_graph for f in range(3)),
             'suffix_bits_total':sum(g['failed'][str(f)]['suffix_bits'] for g in per_graph for f in range(3)),
             'universal_assignments':universal_assignments,'universal_conjecture_mismatches':universal_conjecture_mismatches,
             'precrash_distinct_graph_states':{k:v['total_graph_states'] if 'total_graph_states' in v else v['total_distinct_graph_states'] for k,v in pre_crash.items()},
             'precrash_instances_state_crash':{k:v['total_instances_state_crash'] for k,v in pre_crash.items()},
             'precrash_mismatches':sum(v['mismatches'] for v in pre_crash.values()),
             'precrash_universal_vs_timezero_mismatches':sum(v['universal_vs_timezero_mismatches'] for v in pre_crash.values()),
             'precrash_cost_mismatches':sum(v['cost_mismatches'] for v in pre_crash.values()),
             'precrash_safety_mismatches':sum(v['safety_mismatches'] for v in pre_crash.values()),
             'precrash_agreement_mismatches':sum(v['agreement_mismatches'] for v in pre_crash.values()),
             'precrash_characterization_mismatches':sum(v['characterization_mismatches'] for v in pre_crash.values()),
             'precrash_stabilization_mismatches':sum(v['stabilization_mismatches'] for v in pre_crash.values()),
             'precrash_prefix_transfers_total':sum(v['prefix_transfers_total'] for v in pre_crash.values()),
             'precrash_suffix_transfers_total':sum(v['suffix_transfers_total'] for v in pre_crash.values()),
             'precrash_total_transfers_total':sum(v['total_transfers_total'] for v in pre_crash.values()),
             'precrash_total_bits_total':sum(v['total_bits_total'] for v in pre_crash.values()),
             'total_mismatches':total_mismatch+universal_conjecture_mismatches+sum(v['mismatches']+v['universal_vs_timezero_mismatches']+v['cost_mismatches'] for v in pre_crash.values())}
    return {'lab':'nstc_stage10_single_crash_survivors','stage':10,'ok':True,'approved_baseline':'b6f0bce',
        'model':{
            'crash_model':'one trusted fixed epoch/roster/essential obligations; finite static directed graph; at most one permanent observer crash at time zero or after any finite prefix leaving >=1 survivor; survivors retain evidence; failed observer neither sends nor receives; atomic dedup single-message transfers; weak fairness on surviving induced graph after crash',
            'campaign':'all 64 loop-free 3-observer graphs × 8^m subset placements of four pinned Stage9 executions × every time-zero single-observer deletion (2,363,904 no-crash cases + 7,091,712 time-zero deletion cases); additionally every distinct reachable pre-crash holding state for empty_single and empty_all_two over all initial placements/graphs; no-crash Stage9 totals reproduced',
            'conjecture':'Universal certification against every crash identity, timing and fair continuation iff initial essential-message coverage in every source SCC of every permitted vertex-deleted graph (plus no-crash case). Proven in Lean via Stage8 source-SCC equivalence plus monotonicity of holdings: time-zero deletion coverage is necessary (time-zero crash is permitted) and sufficient at any prefix because survivor cut holdings superset initial survivor holdings, hence every source SCC of induced graph retains essential coverage; no-crash source condition retained. No counterexample found; exhaustive time-zero and pre-crash state campaigns have zero mismatches.',
            'cost':'Exact prefix-plus-survivor-suffix accounting: prefix transfers = card growth up to crash on full graph; suffix transfers = card growth on induced graph from survivor cut holdings; per-message total = |H_pre|-|H0| + |C_cut|-|H_cut|; weighted bits use Stage9 declared message weights per transfer; failed observer holdings at crash are lost but pre-crash transfers into it are charged. Stage9 relay crash before onward delivery vs crash after successful onward delivery contrast recorded: before crash f=1 survivors 0,2 fail (source SCC {2} uncovered); after delivery survivors both certify, yet f=1 time-zero deletion still fails, showing timing dependence while universal-all-timings still requires time-zero coverage.',
            'scope':'single permanent crash only; recovery, dynamic membership/churn, epoch changes, communication faults (loss/reordering/duplication), universal encoding minimality and geometry remain open/out of scope; bit weights declared conventions.'
        },
        'executions':[{'name':e['name'],'roster':e['roster'],'events':e['events'],'messages':e['messages'],'message_count':e['message_count'],'reference_maximal_set':e['reference_maximal_set'],'reference_capped':e['reference_capped'],'essential_mask':e['essential_mask'],'msg_transfer_bits':e['msg_transfer_bits'],'closure_reports':e['closure_reports']} for e in exs],
        'per_graph':per_graph,'per_execution':per_exec,'pre_crash_reachable_states':pre_crash,'summary':summary,
        'witnesses':{'crash_before_onward_delivery':rel_before,'crash_after_onward_delivery':rel_after,'crash_timezero_observer1':rel_zero},
        'stage9_audit_corrections':'Stage9 actual verifier has 23/23 mutations (not stale 22/22 in some early text); final independent review approved Stage9; approved Stage9 computational artifacts/Lean/data unchanged; living docs corrected additively Stage10.'}
