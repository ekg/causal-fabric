"""Stage-6 decidable structural characterization for operational vs dependency distance.

Declared broad fragment (single-input local networks):
  - base_state_filter is None;
  - every event is a local site event (no masks/broadcast/non-local events);
  - each local rule is either constant (no essential deps) or depends essentially
    on exactly one external predecessor p != i and on no other site (no self dep).
On this fragment the criterion predicts exactly:
  d_op(u,v) = 0 for u=v; d_op = d_dep(u,v) if d_dep finite and u accessible
  and v readable; d_op = None otherwise (blocked access or no dependency path).
The criterion is computed structurally from truth-table essential dependencies,
access/read sets and the fragment predicate (no paired-state search). For worlds
outside the fragment it emits explicit outside-fragment reasons and certified
boundary pair statuses/minimal witnesses from the Stage-5 exact operator.
"""
from __future__ import annotations
from collections import deque
from experiments.necessary_causal_geometry.stage5 import general_exact as g5

def essential_deps(rule):
    return g5.essential_deps(rule)

def fragment_reasons(world):
    reasons=set()
    if world.get('base_state_filter') is not None: reasons.add('base_state_filter')
    for ev in world['events']:
        if ev['kind']!='local': reasons.add('nonlocal_event:'+ev['kind'])
    for i,r in enumerate(world['rules']):
        ed=essential_deps(r)
        if i in ed: reasons.add(f'self_dependency:{i}')
        ext=sorted(j for j in ed if j!=i)
        if len(ext)>1: reasons.add(f'multi_external_dependency:{i}:{ext}')
    return sorted(reasons)

def _dep_matrix(world):
    n=world['n']; deps=set()
    for i,r in enumerate(world['rules']):
        for j in essential_deps(r):
            if j!=i: deps.add((j,i))
    dd=[[None]*n for _ in range(n)]
    for s in range(n):
        dd[s][s]=0; q=deque([s])
        while q:
            u=q.popleft()
            for v in range(n):
                if (u,v) in deps and dd[s][v] is None: dd[s][v]=dd[s][u]+1; q.append(v)
    return dd,sorted(deps)

def structural_criterion(world):
    n=world['n']; reasons=fragment_reasons(world); in_frag=(len(reasons)==0)
    dd,deps=_dep_matrix(world)
    exact=g5.reachability_operator(world)
    I=set(world['intervention_sites']); R=set(world['read_sites'])
    rows=[]; failures=[]; frag_match=True
    for u in range(n):
        for v in range(n):
            d=dd[u][v]; sup=exact['d_supplied'][u][v]; op=exact['d_operational'][u][v]
            exact_pair=next(x for x in exact['pair_records'] if x['pair']==[u,v])
            access=(u in I and v in R)
            if in_frag:
                if u==v: pred_op=0; cstatus='diagonal_decidable'
                elif d is None: pred_op=None; cstatus='no_dependency_path'
                elif access: pred_op=d; cstatus='tight_accessible'
                else: pred_op=None; cstatus='blocked_access'
                matches=(pred_op==op)
                if not matches: frag_match=False
                if cstatus=='blocked_access':
                    fw={'type':'access_blocked','pair':[u,v],'d_dep':d,'d_op':None,'minimal_witness':None,
                        'witness_length':None,'witness_minimal':True,'minimality_reason':'access/read condition fails; no admissible word exists'}
                    failures.append(fw)
                elif not matches:
                    fw={'type':'criterion_mismatch','pair':[u,v],'d_dep':d,'predicted':pred_op,'d_op':op,
                        'minimal_witness':exact_pair['minimal_witness'],'witness_length':exact_pair['minimal_witness'] and len(exact_pair['minimal_witness']),
                        'witness_minimal':exact_pair['witness_minimal']}
                    failures.append(fw)
            else:
                pred_op=None; cstatus='outside_fragment'
                matches=None
                fw={'type':'outside_fragment','pair':[u,v],'reasons':reasons,'exact_relation':exact_pair['pair_safety_status'],
                    'd_dep':d,'d_op':op,'d_sup':sup,'minimal_witness':exact_pair['minimal_witness'],
                    'witness_length':None if exact_pair['minimal_witness'] is None else len(exact_pair['minimal_witness']),
                    'witness_minimal':exact_pair['witness_minimal']}
                # store boundary pair witnesses for non-tight or supplied mismatch or representative outside notes
                if not (d==op==sup):
                    failures.append(fw)
                elif u==0 and v==n-1:
                    failures.append(fw)
            rows.append({'pair':[u,v],'in_fragment':in_frag,'criterion_applicable':in_frag,
              'criterion_d_op':pred_op,'criterion_status':cstatus,'criterion_matches_exact':matches,
              'd_dependency':d,'d_operational':op,'d_supplied':sup,
              'exact_relation':exact_pair['pair_safety_status'],'safe_dep_op':d==op,
              'supplied_matches_dep':d==sup,'minimal_witness':exact_pair['minimal_witness'],
              'witness_length':exact_pair['witness_length'],'witness_minimal':exact_pair['witness_minimal'],
              'failure_witness': None if (in_frag and cstatus!='blocked_access' and matches) or (not in_frag and d==op==sup) else next((f for f in failures if f.get('pair')==[u,v]),None)})
    # cone bound and pair classifications
    nonbroadcast=not any(ev['kind']=='broadcast_copy' for ev in world['events'])
    cone_holds=exact['cone_lower_bound_holds']
    tight_pairs=[r['pair'] for r in rows if r['d_dependency'] is not None and r['d_dependency']==r['d_operational']]
    slack_pairs=[{'pair':r['pair'],'d_dep':r['d_dependency'],'d_op':r['d_operational'],'witness':r['minimal_witness']} for r in rows if r['d_dependency'] is not None and r['d_operational'] is not None and r['d_operational']>r['d_dependency']]
    shortcut_pairs=[{'pair':r['pair'],'d_dep':r['d_dependency'],'d_op':r['d_operational'],'witness':r['minimal_witness']} for r in rows if r['d_operational'] is not None and (r['d_dependency'] is None or r['d_operational']<r['d_dependency'])]
    blocked_pairs=[r['pair'] for r in rows if r['d_dependency'] is not None and r['d_operational'] is None]
    return {'world':world['id'],'n':n,'fragment_reasons':reasons,'in_fragment':in_frag,
      'fragment_criterion_exact':frag_match if in_frag else None,
      'nonbroadcast':nonbroadcast,'cone_bound_holds':cone_holds,
      'pair_records':rows,'failure_witnesses':failures,'failure_count':len(failures),
      'tight_pairs':tight_pairs,'slack_pairs':slack_pairs,'shortcut_pairs':shortcut_pairs,'blocked_pairs':blocked_pairs,
      'd_dependency_matrix':dd,'d_supplied_matrix':exact['d_supplied'],'d_operational_matrix':exact['d_operational'],
      'd_exact':exact}

def _stage5_sweep_worlds():
    worlds=[]
    fvs=[None,{'site':0,'value':0},{'site':2,'value':0},{'site':2,'value':1}]
    for fv in fvs:
        worlds.append(g5.chain_world(3,'full',fv,noise=1,damage=0,repair=0,control='local'))
    for acc in ('full','restricted'):
        for rep in (0,4):
            for pol in ('clear','set'):
                for ctrl in ('local','static','broadcast'):
                    worlds.append(g5.chain_world(3,acc,None,noise=1,damage=4,repair=rep,repair_policy=pol,control=ctrl,broadcast_source=0 if ctrl=='broadcast' else None))
    for gs in (None,2):
        for filt in (None,{'site':2,'value':0}):
            worlds.append(g5.chain_world(4,'full',filt,noise=1,damage=8,repair=8,repair_policy='clear',control='local',gate_site=gs))
    return worlds

def _extended_worlds():
    base=_stage5_sweep_worlds(); out=list(base); seen={w['id'] for w in out}
    def add(w):
        if w['id'] not in seen: seen.add(w['id']); out.append(w)
    # centralized control sweep (Stage-6 extension)
    for n in (2,3,4):
        for acc in ('full','restricted'):
            for pol in ('clear','set'):
                add(g5.chain_world(n,acc,None,noise=1,damage=1<<(n-1),repair=1<<(n-1),repair_policy=pol,control='centralized'))
    for n in (2,3):
        for filt in ({'site':0,'value':0},{'site':n-1,'value':1}):
            add(g5.chain_world(n,'full',filt,noise=1,damage=1<<(n-1),repair=1<<(n-1),repair_policy='clear',control='centralized'))
    # small-n and single-input fragment classes
    for n in (2,3):
        add(g5.chain_world(n,'full',None,noise=0,damage=0,repair=0,control='local'))
        add(g5.chain_world(n,'full',None,noise=0,damage=0,repair=0,control='static'))
        add(g5.chain_world(n,'restricted',None,noise=0,damage=0,repair=0,control='local'))
        add(g5.chain_world(n,'full',None,noise=1,damage=0,repair=0,control='local'))
    # n=2 inverter single-input fragment
    rules=[g5.truth([0],lambda a:0),g5.truth([0],lambda a:not a)]
    add(g5.make_world('stage6_inverter_n2_fragment',2,rules,control='local'))
    # n=3 branch single-input fragment (two children of site0)
    rules3=[g5.truth([0],lambda a:0),g5.truth([0],lambda a:a),g5.truth([0],lambda a:not a)]
    add(g5.make_world('stage6_branch_single_input_n3',3,rules3,control='local'))
    # gate wrapper n2 outside fragment
    add(g5.chain_world(2,'full',None,noise=0,damage=0,repair=0,control='local',gate_site=1))
    # broadcast small n2/n3
    for n in (2,3): add(g5.chain_world(n,'full',None,noise=0,damage=0,repair=0,control='broadcast'))
    return out

def _star_world():
    n=3
    rules=[g5.truth([1,2],lambda a,b:a or b),g5.truth([0],lambda a:a),g5.truth([0],lambda a:a)]
    return g5.make_world('stage6_star_n3_outside_fragment_tight',n,rules,control='local',gate_site=None)

def build_structural_study():
    worlds=_extended_worlds()
    crits=[structural_criterion(w) for w in worlds]
    frag=[c for c in crits if c['in_fragment']]
    outside=[c for c in crits if not c['in_fragment']]
    frag_exact=all(c['fragment_criterion_exact'] is True for c in frag)
    nonbroadcast_cone=all(c['cone_bound_holds'] for c in crits if c['nonbroadcast'])
    # boundary counterexamples certified
    bw=g5.chain_world(3,'full',None,noise=0,damage=0,repair=0,control='broadcast')
    bc=structural_criterion(bw); bpair=next(r for r in bc['pair_records'] if r['pair']==[0,2])
    gw=g5.conflict_network_world(4); gc=structural_criterion(gw); gpair=next(r for r in gc['pair_records'] if r['pair']==[0,3])
    sw=_star_world(); sc=structural_criterion(sw); spair=next(r for r in sc['pair_records'] if r['pair']==[1,2])
    boundary={
      'broadcast_shortcut':{'world':bw['id'],'in_fragment':bc['in_fragment'],'fragment_reasons':bc['fragment_reasons'],
        'pair':[0,2],'d_dep':bpair['d_dependency'],'d_op':bpair['d_operational'],'d_sup':bpair['d_supplied'],
        'exact_relation':bpair['exact_relation'],'witness':bpair['minimal_witness'],'witness_minimal':bpair['witness_minimal'],
        'certified_failure':'broadcast shortcut outside fragment; d_op<d_dep witness B'},
      'gate_conflict_delay':{'world':gw['id'],'in_fragment':gc['in_fragment'],'fragment_reasons':gc['fragment_reasons'],
        'pair':[0,3],'d_dep':gpair['d_dependency'],'d_op':gpair['d_operational'],'d_sup':gpair['d_supplied'],
        'exact_relation':gpair['exact_relation'],'witness':gpair['minimal_witness'],'witness_minimal':gpair['witness_minimal'],
        'certified_failure':'gate-conflict delayed outside fragment; d_dep=d_sup=3 < d_op=4 witness [1,2,3,3]'},
      'outside_fragment_tight':{'world':sw['id'],'in_fragment':sc['in_fragment'],'fragment_reasons':sc['fragment_reasons'],
        'pair':[1,2],'d_dep':spair['d_dependency'],'d_op':spair['d_operational'],'d_sup':spair['d_supplied'],
        'exact_relation':spair['exact_relation'],'witness':spair['minimal_witness'],'witness_minimal':spair['witness_minimal'],
        'certified_failure':'outside fragment (multi-external OR hub) yet d_dep=d_op tight; shows fragment is sufficient not necessary'}}
    return {'worlds':worlds,'criteria':crits,'world_count':len(worlds),
      'fragment_world_count':len(frag),'outside_fragment_world_count':len(outside),
      'fragment_criterion_exact_all':frag_exact,'nonbroadcast_cone_holds_all':nonbroadcast_cone,
      'control_centralized_count':sum(1 for w in worlds if w.get('control')=='centralized'),
      'small_n_count':sum(1 for w in worlds if w['n']<=2),
      'broadcast_world_count':sum(1 for w in worlds if any(e['kind']=='broadcast_copy' for e in w['events'])),
      'mask_or_filter_outside_count':sum(1 for c in outside if any(r in ('base_state_filter','nonlocal_event:flip_mask','nonlocal_event:clear_mask','nonlocal_event:set_mask') for r in c['fragment_reasons'])),
      'boundary_counterexamples':boundary,
      'criterion_definition':{
        'fragment':'single_input_local: base_state_filter None, all events local, each rule constant (no essential deps) or essential deps exactly one external predecessor != self and no self dep',
        'prediction':'for fragment: d_op_exact(u,v)=0 diag; d_dep if finite and u accessible/v readable; None otherwise (no dep path or blocked); pair statuses diagonal/no_dependency_path/tight_accessible/blocked_access; minimal failures access_blocked with no word',
        'outside_fragment':'decidable reasons list (wire reasons) + exact boundary pair statuses/minimal witnesses from Stage5 operator; no sound/complete structural formula claimed'},
      'search_space_bound':{'field':'n sites; State space 2^n; pair-state BFS space 2^(2n); exact operator also E event transitions; structural criterion polynomial in n^2 for supplied/dep matrices and linear rule tables','max_n_in_study':max(w['n'] for w in worlds)},
      'minimal_failure_witness_count':sum(len(c['failure_witnesses']) for c in crits)}
