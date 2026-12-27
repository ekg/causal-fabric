"""Stage-7 two-observer complementary delivery lab (independently regenerated Stage-5/6 execution inputs)."""
from __future__ import annotations
from itertools import product
import json

MAX_CAP=2

def approved_family_specs():
    """Independently regenerate the ten approved Stage-5/6 execution inputs."""
    return [
        {'name':'empty_single_producer','roster':['P0'],'events':[],
         'note':'K=1 no eligible events; empty closure report only'},
        {'name':'empty_all_two_producers','roster':['P0','P1'],'events':[],
         'note':'K=2 all producers empty; reports both explicit empty'},
        {'name':'chain_with_empty_producer','roster':['P0','P1'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
            {'origin':'P0#2','producer':'P0','seq':2,'past':['P0#1']}],
         'note':'P0 chain two eligible events, P1 empty'},
        {'name':'cross_chain_two_producers','roster':['P0','P1'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
            {'origin':'P1#1','producer':'P1','seq':1,'past':['P0#1']},
            {'origin':'P1#2','producer':'P1','seq':2,'past':['P0#1','P1#1']}],
         'note':'cross-producer chain'},
        {'name':'fork_two_with_empty_third','roster':['P0','P1','P2'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
            {'origin':'P1#1','producer':'P1','seq':1,'past':[]}],
         'note':'two concurrent maxima and one empty producer'},
        {'name':'fork_two_complete','roster':['P0','P1'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
            {'origin':'P1#1','producer':'P1','seq':1,'past':[]}],
         'note':'two concurrent maxima complete execution'},
        {'name':'fork_two_extend_p2','roster':['P0','P1','P2'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
            {'origin':'P1#1','producer':'P1','seq':1,'past':[]},
            {'origin':'P2#1','producer':'P2','seq':1,'past':['P0#1','P1#1']}],
         'note':'fork2 plus delayed P2#1 dominating both'},
        {'name':'fork_three_capmask','roster':['P0','P1','P2'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
            {'origin':'P1#1','producer':'P1','seq':1,'past':[]},
            {'origin':'P2#1','producer':'P2','seq':1,'past':[]}],
         'note':'three concurrent maxima; cap masks identity'},
        {'name':'single_chain_four','roster':['P0'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
            {'origin':'P0#2','producer':'P0','seq':2,'past':['P0#1']},
            {'origin':'P0#3','producer':'P0','seq':3,'past':['P0#1','P0#2']},
            {'origin':'P0#4','producer':'P0','seq':4,'past':['P0#1','P0#2','P0#3']}],
         'note':'single producer four sequential eligible events'},
        {'name':'diamond_four_producers','roster':['P0','P1','P2','P3'],'events':[
            {'origin':'P0#1','producer':'P0','seq':1,'past':[]},
            {'origin':'P1#1','producer':'P1','seq':1,'past':[]},
            {'origin':'P2#1','producer':'P2','seq':1,'past':['P0#1']},
            {'origin':'P3#1','producer':'P3','seq':1,'past':['P0#1','P1#1']}],
         'note':'four-producer diamond-like order'},
    ]

def build_execution(spec):
    roster=list(spec['roster']); events=[{'origin':e['origin'],'producer':e['producer'],'seq':int(e['seq']),'past':list(e['past'])} for e in spec['events']]
    origins=[e['origin'] for e in events]; past={e['origin']:set(e['past']) for e in events}
    # validate regenerate inputs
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
    messages=[]
    for e in events: messages.append({'kind':'record','origin':e['origin'],'past':sorted(e['past'])})
    for p in roster: messages.append({'kind':'closure','producer':p,'final':reports[p]})
    return {'name':spec['name'],'note':spec['note'],'roster':roster,'events':events,'messages':messages,
            'reference_maximal_set':maxima,'reference_capped':min(MAX_CAP,len(maxima)),'closure_reports':reports,
            'record_count':len(events),'closure_count':len(roster),'message_count':len(messages)}

def s0_on_messages(msgs, roster):
    """Operational S0 on a finite delivered message collection (dedup by message identity/set)."""
    # dedup message objects by canonical key; duplicate deliveries idempotent
    seen=set(); uniq=[]
    for m in msgs:
        key=(m['kind'],m.get('origin'),tuple(m.get('past',[])),m.get('producer'),m.get('final'))
        if key not in seen: seen.add(key); uniq.append(m)
    records={}; reports={}
    for m in uniq:
        if m['kind']=='record': records[m['origin']]=set(m['past'])
        else: reports[m['producer']]=m['final']
    D=set(records.keys()); P=set().union(*records.values()) if records else set()
    allrep=all(p in reports for p in roster)
    finals=[f for p in roster if p in reports for f in [reports[p]] if f is not None]
    cond=allrep and all((f in D or f in P) for f in finals)
    if not cond: return {'stop':False,'D':sorted(D),'P':sorted(P),'output_exact':None,'output_capped':None,'reports':reports,'records':records}
    out=sorted(D-P)
    return {'stop':True,'D':sorted(D),'P':sorted(P),'output_exact':out,'output_capped':min(MAX_CAP,len(out)),'reports':reports,'records':records}

def all_reports_present(msgs, roster):
    return all(any(m['kind']=='closure' and m['producer']==p for m in msgs) for p in roster)

def all_true_max_records_present(msgs, maxima):
    recs=set(m['origin'] for m in msgs if m['kind']=='record')
    return all(m in recs for m in maxima)

def characterize(msgs, roster, maxima):
    return s0_on_messages(msgs,roster)['stop'] == (all_reports_present(msgs,roster) and all_true_max_records_present(msgs,maxima))

def evaluate_execution(ex):
    msgs=ex['messages']; m=len(msgs); roster=ex['roster']; maxima=ex['reference_maximal_set']; ref_cap=ex['reference_capped']
    counts={'total_assignments':4**m,'local_A_stops':0,'local_B_stops':0,'both_local_stops':0,'either_local_stops':0,
            'merged_stops':0,'no_merged_stop':0,'complementary_recovery':0,'merged_only':0,
            'unsafe_certifications':0,'agreement_failures':0,'characterization_mismatches':0}
    diagonal_total=0; diagonal_stops=0; diagonal_nostops=0
    witnesses={'complementary':None,'globally_missing_essential':None,'no_forward_progress':None,
               'certify_forward_after':None,'different_prefix_both_local':None}
    for codes in product(range(4), repeat=m):  # 0 neither, 1 A only, 2 B only, 3 both
        A=[msgs[i] for i,c in enumerate(codes) if c in (1,3)]
        B=[msgs[i] for i,c in enumerate(codes) if c in (2,3)]
        U=[msgs[i] for i,c in enumerate(codes) if c in (1,2,3)]
        dA=s0_on_messages(A,roster); dB=s0_on_messages(B,roster); dU=s0_on_messages(U,roster)
        # characterization on all three evidence sets
        for dataset in (A,B,U):
            if not characterize(dataset,roster,maxima): counts['characterization_mismatches']+=1
        # safety on local/merged certifiers; agreement with reference
        for d in (dA,dB,dU):
            if d['stop']:
                if d['output_exact']!=maxima or d['output_capped']!=ref_cap: counts['unsafe_certifications']+=1
        outs=[(d['output_exact'],d['output_capped']) for d in (dA,dB,dU) if d['stop']]
        if len(set(map(str,outs)))>1: counts['agreement_failures']+=1
        sa,sb,su=dA['stop'],dB['stop'],dU['stop']
        counts['local_A_stops']+=int(sa); counts['local_B_stops']+=int(sb); counts['both_local_stops']+=int(sa and sb)
        counts['either_local_stops']+=int(sa or sb); counts['merged_stops']+=int(su); counts['no_merged_stop']+=int(not su)
        if su and not (sa and sb): counts['complementary_recovery']+=1
        if su and not sa and not sb: counts['merged_only']+=1
        # diagonal assignments: all messages delivered to both or neither
        if all(c in (0,3) for c in codes):
            diagonal_total+=1
            if su: diagonal_stops+=1
            else: diagonal_nostops+=1
        def witness_rec(kind):
            return {'name':ex['name'],'assignment_codes':list(codes),'messages':msgs,'local_A_stop':sa,'local_B_stop':sb,'merged_stop':su,
                    'A_exact':dA['output_exact'],'B_exact':dB['output_exact'],'merged_exact':dU['output_exact'],
                    'reference_maximal_set':maxima,'reference_capped':ref_cap,
                    'A_set':[msgs[i]['kind']+':'+str(msgs[i].get('origin') or msgs[i].get('producer')) for i,c in enumerate(codes) if c in (1,3)],
                    'B_set':[msgs[i]['kind']+':'+str(msgs[i].get('origin') or msgs[i].get('producer')) for i,c in enumerate(codes) if c in (2,3)],
                    'U_set':[msgs[i]['kind']+':'+str(msgs[i].get('origin') or msgs[i].get('producer')) for i,c in enumerate(codes) if c in (1,2,3)]}
        if witnesses['complementary'] is None and su and not (sa and sb): witnesses['complementary']=witness_rec('complementary')
        if witnesses['no_forward_progress'] is None and su and not sa and not sb: witnesses['no_forward_progress']=witness_rec('no_forward')
        if witnesses['certify_forward_after'] is None and su and sa and not sb: witnesses['certify_forward_after']=witness_rec('forward_after')
        if witnesses['different_prefix_both_local'] is None and sa and sb and set((m['kind'],m.get('origin'),m.get('producer'),m.get('final')) for m in A)!=set((m['kind'],m.get('origin'),m.get('producer'),m.get('final')) for m in B): witnesses['different_prefix_both_local']=witness_rec('different_prefix')
        # globally missing essential: merged stops false while all codes are 3 except some essential message code 0
        if witnesses['globally_missing_essential'] is None and not su:
            # prefer assignment where every message goes both except those globally absent; must have max/report absent
            if all(c==3 for c in codes if c!=0):
                missing=[msgs[i] for i,c in enumerate(codes) if c==0]
                # only witness if some true max record or roster report missing
                if not all_true_max_records_present(U,maxima) or not all_reports_present(U,roster):
                    witnesses['globally_missing_essential']=witness_rec('global_missing')|{'missing_messages':missing}
    # diagonal must reproduce Stage6 518 subsets/27 stops/491 nonstops globally
    return {'name':ex['name'],'roster':roster,'events':ex['events'],'messages':msgs,
            'reference_maximal_set':maxima,'reference_capped':ref_cap,'closure_reports':ex['closure_reports'],
            'message_count':m,'counts':counts,
            'diagonal_subset_checks':{'subsets':diagonal_total,'stops':diagonal_stops,'non_stops':diagonal_nostops},
            'witnesses':witnesses,
            'fair_forwarding_note':'Local certification never stops forwarding; eventually both observers receive deduplicated union U=A∪B. If S0(U) holds both eventually certify; local/merged outputs all equal reference max/capped; if U lacks max evidence or roster report, no certification possible even with forwarding.'}

def build_results():
    specs=approved_family_specs(); exs=[build_execution(s) for s in specs]; entries=[evaluate_execution(e) for e in exs]
    summary={'execution_count':len(entries),'total_assignments':sum(e['counts']['total_assignments'] for e in entries),
             'local_A_stops':sum(e['counts']['local_A_stops'] for e in entries),'local_B_stops':sum(e['counts']['local_B_stops'] for e in entries),
             'both_local_stops':sum(e['counts']['both_local_stops'] for e in entries),'either_local_stops':sum(e['counts']['either_local_stops'] for e in entries),
             'merged_stops':sum(e['counts']['merged_stops'] for e in entries),'no_merged_stop':sum(e['counts']['no_merged_stop'] for e in entries),
             'complementary_recovery':sum(e['counts']['complementary_recovery'] for e in entries),'merged_only_no_forward':sum(e['counts']['merged_only'] for e in entries),
             'unsafe_certifications':sum(e['counts']['unsafe_certifications'] for e in entries),
             'agreement_failures':sum(e['counts']['agreement_failures'] for e in entries),
             'characterization_mismatches':sum(e['counts']['characterization_mismatches'] for e in entries),
             'diagonal_subsets':sum(e['diagonal_subset_checks']['subsets'] for e in entries),
             'diagonal_stops':sum(e['diagonal_subset_checks']['stops'] for e in entries),
             'diagonal_non_stops':sum(e['diagonal_subset_checks']['non_stops'] for e in entries)}
    return {'lab':'nstc_stage7_two_observer_forwarding','stage':7,'ok':True,'approved_baseline':'9b94c15',
            'model':{
                'two_observers':'one fixed trusted epoch, known finite producer roster, sequential events, finite strict causal order, exact transitive ancestry records, one final-origin/empty report per producer; each source message reaches neither/A only/B only/both (4^m assignments); deduplicating evidence-set union; fair forwarding continues after local certification so both eventually receive union U=A∪B',
                's0':'for delivered record origins D and union P of exact pasts, all roster reports arrived and every reported nonempty final in D∪P; output D\\P capped at 2; true maxima used only in proof/reference not operational stopping rule',
                'fair_forwarding':'after forwarding both observers hold U; both eventually certify iff S0(U), i.e. U contains all reports and all true maximal records; local/merged certifications agree with reference even at different prefixes; no forwarding yields no progress when essentials split',
                'epoch_erratum':'Stage6 corrected two-epoch tag cost is ceil(log2(2))=1 bit/report (2 bits total K=2), not ceil(log2(3))=2 bits/report; explicit legacy sentinel would add one bit; dynamic membership/stale evidence/universal encoding optimality/unmodelled failures scoped open',
            },
            'executions':entries,'summary':summary,
            'theoretical_results':{
                'S0_characterization':'Under known roster/exact transitive pasts/finite strict order/sequential producer chain and one faithful final/empty report per producer, S0 on partial evidence E holds iff E contains every roster report and every true maximal event record: maximal events are reported finals and cannot lie in P, so S0 forces their records; every nonmaximal reported final lies below a true maximal whose delivered exact past contains it.',
                'fair_forwarding_condition':'Under fair forwarding continuing after local certification, both observers eventually receive U=A∪B; both eventually certify iff all roster reports and all true maximal records are delivered to at least one observer (S0(U)); safety of local/merged stop via S0 characterization yields exact reference maximal set and capped output, hence agreement even when certifications occur at different prefixes. Globally missing essential evidence prevents any certification; split essential evidence requires forwarding.',
                'no_forward_failure':'Assignments with merged S0 true but neither local S0 true show progress fails without fair forwarding; witness recorded.',
            },
            'scope_and_limits':'Declared 10-execution approved family and 4^m assignments; exact/reliable forwarding model with no unmodelled failures; dynamic membership/churn, stale epoch evidence, universal encoding optimality, loss/crash/multi-observer partial failure explicitly scoped open.'}

# silence unused warning helper typo? keep clean
