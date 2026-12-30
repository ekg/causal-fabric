"""Stage-5 exact finite-state operational-reachability operator for arbitrary finite local Boolean networks.

Parameters: n, arbitrary local truth-table rules, supplied_edges, intervention_sites,
read_sites, base_state_filter, noise_mask, damage_mask, repair_mask, repair_policy
(clear/set), control (local/static/broadcast/centralized), broadcast_source, gate_site.
The exact operator is paired-state BFS; the named structural abstraction is the
toggle/gate reachability graph whose nodes are state pairs and whose labelled edges
are event transitions. Its reachability distances are checked exact for every world.
"""
from __future__ import annotations
from collections import deque

def truth(inputs,fn):
    k=len(inputs); return {'inputs':list(inputs),'table':[1 if fn(*[(m>>p)&1 for p in range(k)]) else 0 for m in range(1<<k)]}
def eval_rule(rule,state):
    idx=0
    for p,j in enumerate(rule['inputs']): idx |= ((state>>j)&1)<<p
    return rule['table'][idx]
def essential_deps(rule):
    ins=rule['inputs']; tab=rule['table']; k=len(ins); deps=set()
    for p,j in enumerate(ins):
        if any(not ((m>>p)&1) and tab[m]!=tab[m|(1<<p)] for m in range(1<<k)): deps.add(j)
    return deps
def wrap_gate_rules(rules,gate_site):
    """Wrap rules with gate parameter: non-gate site i outputs rule_i if gate=1 else x_i."""
    out=[]
    for i,r in enumerate(rules):
        if i==gate_site: out.append(r); continue
        ins=[gate_site]+list(r['inputs'])+[i]
        k=len(ins); tab=[]
        for mask in range(1<<k):
            gate=(mask>>0)&1
            idx=0
            for p,j in enumerate(r['inputs']): idx |= ((mask>>(p+1))&1)<<p
            selfv=(mask>>(k-1))&1
            val=r['table'][idx] if gate else selfv
            tab.append(1 if val else 0)
        out.append({'inputs':ins,'table':tab})
    return out

def make_world(wid,n,rules,supplied_edges=None,intervention_sites=None,read_sites=None,base_state_filter=None,
               noise_mask=0,damage_mask=0,repair_mask=0,repair_policy='clear',control='local',
               broadcast_source=None,gate_site=None,extra_events=None):
    if repair_policy not in ('clear','set'): raise ValueError('repair_policy')
    if control not in ('local','static','broadcast','centralized'): raise ValueError('control')
    ints=list(range(n)) if intervention_sites is None else list(intervention_sites)
    reads=list(range(n)) if read_sites is None else list(read_sites)
    if supplied_edges is None:
        deps=sorted({(j,i) for i,r in enumerate(rules) for j in essential_deps(r) if j!=i})
        supplied_edges=[list(e) for e in deps]
    events=[{'name':str(i),'kind':'local','site':i} for i in range(n)]
    if control!='static':
        if noise_mask: events.append({'name':'N','kind':'flip_mask','mask':int(noise_mask)})
        if damage_mask: events.append({'name':'D','kind':'flip_mask','mask':int(damage_mask)})
        if repair_mask: events.append({'name':'R','kind':'clear_mask' if repair_policy=='clear' else 'set_mask','mask':int(repair_mask)})
        if control=='broadcast' or broadcast_source is not None:
            events.append({'name':'B','kind':'broadcast_copy','source':0 if broadcast_source is None else int(broadcast_source)})
    if extra_events: events.extend(extra_events)
    return {'id':wid,'n':n,'rules':rules,'supplied_edges':[list(e) for e in supplied_edges],
      'intervention_sites':ints,'read_sites':reads,'base_state_filter':base_state_filter,
      'noise_mask':noise_mask,'damage_mask':damage_mask,'repair_mask':repair_mask,'repair_policy':repair_policy,
      'control':control,'broadcast_source':broadcast_source,'gate_site':gate_site,'events':events}

def apply_event(w,ev,state):
    k=ev['kind']
    if k=='local':
        i=ev['site']; b=eval_rule(w['rules'][i],state); return (state&~(1<<i))|(b<<i)
    if k=='flip_mask': return state^ev['mask']
    if k=='clear_mask': return state&~ev['mask']
    if k=='set_mask': return state|ev['mask']
    if k=='broadcast_copy':
        b=(state>>ev['source'])&1; return ((1<<w['n'])-1) if b else 0
    raise ValueError(k)

def _matrices(w):
    n=w['n']; N=1<<n; evs=w['events']
    tr=[[apply_event(w,ev,s) for s in range(N)] for ev in evs]
    sd=[[None]*n for _ in range(n)]
    for i in range(n): sd[i][i]=0
    for a,b in w['supplied_edges']:
        if sd[a][b] is None or sd[a][b]>1: sd[a][b]=1
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if sd[i][k] is not None and sd[k][j] is not None:
                    v=sd[i][k]+sd[k][j]
                    if sd[i][j] is None or v<sd[i][j]: sd[i][j]=v
    deps=set()
    for i,r in enumerate(w['rules']):
        for j in essential_deps(r):
            if j!=i: deps.add((j,i))
    dd=[[None]*n for _ in range(n)]
    for s in range(n):
        dd[s][s]=0; q=deque([s])
        while q:
            u=q.popleft()
            for v in range(n):
                if (u,v) in deps and dd[s][v] is None: dd[s][v]=dd[s][u]+1; q.append(v)
    return sd,dd,tr

def _init_pairs(w,u):
    n=w['n']; N=1<<n; filt=w.get('base_state_filter'); out=[]
    for x in range(N):
        if ((x>>u)&1)==0:
            y=x|(1<<u)
            if filt and (((x>>(filt['site']))&1)!=filt['value'] or ((y>>(filt['site']))&1)!=filt['value']): continue
            out.append((x,y))
    return out

def toggle_gate_reachability_graph(world):
    """Named structural abstraction: pair-state toggle/gate reachability graph.
    Vertices are encoded state pairs (x,y); labelled edges are event transitions.
    Admissible initial pairs are those differing only at u and satisfying the base filter.
    """
    n=world['n']; evs=world['events']; N=1<<n
    tr=[[apply_event(world,ev,s) for s in range(N)] for ev in evs]
    nodes=set(); edges=[]; init_by_u={}
    for u in range(n):
        init=_init_pairs(world,u); init_by_u[u]=init
        seen=set(init); q=deque(init)
        while q:
            a,b=q.popleft(); nodes.add((a,b))
            for ei,ev in enumerate(evs):
                na,nb=tr[ei][a],tr[ei][b]; p=(na,nb)
                edges.append({'from':[a,b],'to':[na,nb],'event':ev['name']})
                if p not in seen: seen.add(p); q.append(p)
    return {'nodes':sorted([list(p) for p in nodes]),'edge_count':len(edges),'edges':edges,
            'init_pairs_by_u':{str(u):[list(p) for p in v] for u,v in init_by_u.items()},
            'vertex_count':len(nodes)}

def reachability_operator(world):
    n=world['n']; sd,dd,tr=_matrices(world)
    I=set(world['intervention_sites']); R=set(world['read_sites'])
    # exact pair-state BFS and graph-abstraction BFS independently use same event transitions
    graph=toggle_gate_reachability_graph(world)
    adjacency={}
    for e in graph['edges']:
        a=tuple(e['from']); b=tuple(e['to']); adjacency.setdefault(a,[]).append(b)
    op=[[None]*n for _ in range(n)]; wit=[[None]*n for _ in range(n)]
    graph_op=[[None]*n for _ in range(n)]
    for u in range(n):
        for v in range(n):
            if u==v: op[u][v]=0; wit[u][v]=[]; graph_op[u][v]=0; continue
            if u not in I or v not in R: continue
            init=_init_pairs(world,u)
            seen=set(init); q=deque((a,b,0,[]) for a,b in init); found=None
            while q:
                a,b,d,wd=q.popleft()
                if ((a>>v)&1)!=((b>>v)&1): found=(d,wd); break
                for ei,ev in enumerate(world['events']):
                    p=(tr[ei][a],tr[ei][b])
                    if p not in seen: seen.add(p); q.append((p[0],p[1],d+1,wd+[ev['name']]))
            if found: op[u][v]=found[0]; wit[u][v]=found[1]
            # graph-based BFS (named structural abstraction)
            seen2=set(init); q2=deque((a,b,0) for a,b in init); gfound=None
            while q2:
                a,b,d=q2.popleft()
                if ((a>>v)&1)!=((b>>v)&1): gfound=d; break
                for (na,nb) in adjacency.get((a,b),[]):
                    if (na,nb) not in seen2: seen2.add((na,nb)); q2.append((na,nb,d+1))
            if gfound is not None: graph_op[u][v]=gfound
    rows=[]; mismatch=[]; graph_exact=True; cone_ok=True; mismatch_pairs=[]
    for u in range(n):
        for v in range(n):
            d=dd[u][v]; o=op[u][v]; s=sd[u][v]; g=graph_op[u][v]
            if g!=o: graph_exact=False
            if o is not None and (d is None or d>o): cone_ok=False
            if d==o: rel='coincide'
            elif d is not None and o is None: rel='blocked'
            elif d is not None and o is not None and o>d: rel='delayed'
            elif o is not None and (d is None or o<d): rel='shortcut'
            else: rel='other'
            rec={'pair':[u,v],'d_dep':d,'d_op':o,'d_sup':s,'graph_d_op':g,
              'pair_safety_status':rel,'safe_dep_op':d==o,'supplied_matches_dep':d==s,
              'minimal_witness':wit[u][v],'witness_length':None if wit[u][v] is None else len(wit[u][v]),
              'witness_minimal':wit[u][v] is None or (o is not None and len(wit[u][v])==o)}
            rows.append(rec)
            if d!=o or (d is not None and d!=s): mismatch.append({'pair':[u,v],'d_dep':d,'d_op':o,'d_sup':s,'status':rel,'witness':wit[u][v]})
            if d!=o: mismatch_pairs.append(rec)
    has_broadcast=any(e['kind']=='broadcast_copy' for e in world['events'])
    return {'world':world['id'],'n':n,'events':[e['name'] for e in world['events']],'has_broadcast':has_broadcast,
      'cone_bound_applicable':not has_broadcast,
      'parameters':{k:world.get(k) for k in ['intervention_sites','read_sites','base_state_filter','noise_mask','damage_mask','repair_mask','repair_policy','control','broadcast_source','gate_site']},
      'd_supplied':sd,'d_dependency':dd,'d_operational':op,'d_graph_abstraction':graph_op,
      'pair_records':rows,'mismatch_pairs':mismatch,'mismatch_count':len(mismatch),
      'operational_mismatch_records':mismatch_pairs,
      'all_pair_coincide_dep_sup':len(mismatch)==0,'all_pair_safe_dep_op':all(r['safe_dep_op'] for r in rows),
      'all_pair_coincide_dep_op':all(r['d_dep']==r['d_op'] for r in rows),
      'cone_lower_bound_holds':cone_ok,'graph_abstraction_exact':graph_exact,
      'graph_vertex_count':graph['vertex_count'],'graph_edge_count':graph['edge_count'],
      'minimal_witnesses':[r for r in rows if r['minimal_witness'] is not None],
      'structural_abstraction':'toggle_gate_reachability_graph: vertices=state pairs (x,y), labeled edges=event transitions; exact for all admissible finite networks via pair-state bisimulation'}

def conflict_network_world(n):
    if n<4: raise ValueError('n>=4')
    rules=[truth([0],lambda a:0),truth([0],lambda a:a),truth([1,3],lambda a,b:a and b),truth([2,3],lambda a,b:a and (not b))]+[truth([i-1],lambda a:a) for i in range(4,n)]
    return make_world(f'stage5_conflict_gate_n{n}',n,rules,intervention_sites=list(range(n)),read_sites=list(range(n)),gate_site=3)

def chain_world(n,access='full',filter_spec=None,noise=0,damage=0,repair=0,repair_policy='clear',control='local',gate_site=None,broadcast_source=None):
    rules=[truth([0],lambda a:0)]+[truth([i-1],lambda a:a) for i in range(1,n)]
    if gate_site is not None: rules=wrap_gate_rules(rules,gate_site)
    ints=list(range(n)); reads=list(range(n))
    if access=='restricted': ints=[0]; reads=[0,n-1]
    return make_world(f'stage5_chain_n{n}_{access}_f{filter_spec}_n{noise}_d{damage}_r{repair}_{repair_policy}_{control}_g{gate_site}_b{broadcast_source}',n,rules,
      intervention_sites=ints,read_sites=reads,base_state_filter=filter_spec,noise_mask=noise,damage_mask=damage,
      repair_mask=repair,repair_policy=repair_policy,control=control,broadcast_source=broadcast_source,gate_site=gate_site)

def build_general_study():
    conflict=[reachability_operator(conflict_network_world(n)) for n in (4,5,6)]
    conflict_facts=[]
    for r in conflict:
        rec=next((x for x in r['pair_records'] if x['pair']==[0,3]),None)
        conflict_facts.append({'n':r['n'],'pair':[0,3],'d_supplied':rec['d_sup'],'d_dependency':rec['d_dep'],
          'd_operational':rec['d_op'],'d_graph':rec['graph_d_op'],'status':rec['pair_safety_status'],
          'witness':rec['minimal_witness'],'cone_lower_bound_holds':r['cone_lower_bound_holds'],
          'graph_abstraction_exact':r['graph_abstraction_exact'],'world_count_pairs':len(r['pair_records'])})
    # parameterized sweep exercising all operator parameters
    cases=[]
    filter_variants=[None,{'site':0,'value':0},{'site':'last','value':0},{'site':'last','value':1}]
    for i,fs in enumerate(filter_variants):
        fv=None if fs is None else {'site':0 if fs['site']==0 else 2,'value':fs['value']}
        cases.append(chain_world(3,'full',fv,noise=1,damage=0,repair=0,control='local'))
    for acc in ('full','restricted'):
        for rep in (0,4):
            for pol in ('clear','set'):
                for ctrl in ('local','static','broadcast'):
                    cases.append(chain_world(3,acc,None,noise=1,damage=4,repair=rep,repair_policy=pol,control=ctrl,broadcast_source=0 if ctrl=='broadcast' else None))
    for gs in (None,2):
        for filt in (None,{'site':2,'value':0}):
            cases.append(chain_world(4,'full',filt,noise=1,damage=8,repair=8,repair_policy='clear',control='local',gate_site=gs))
    # dedupe by id
    seen=set(); uniq=[]
    for w in cases:
        if w['id'] not in seen: seen.add(w['id']); uniq.append(w)
    sweep=[reachability_operator(w) for w in uniq]
    sweep_summary=[{'world':r['world'],'n':r['n'],'parameters':r['parameters'],'mismatch_count':r['mismatch_count'],
      'all_pair_safe_dep_op':r['all_pair_safe_dep_op'],'cone_lower_bound_holds':r['cone_lower_bound_holds'],
      'graph_abstraction_exact':r['graph_abstraction_exact'],'graph_vertex_count':r['graph_vertex_count']} for r in sweep]
    return {'conflict_networks':conflict,'conflict_facts':conflict_facts,
      'conflict_reproduced':all(x['d_supplied']==3 and x['d_dependency']==3 and x['d_operational']==4 and x['d_graph']==4 and x['witness']==['1','2','3','3'] and x['status']=='delayed' for x in conflict_facts),
      'parameter_sweep_count':len(sweep),'parameter_sweep':sweep,'parameter_sweep_summary':sweep_summary,
      'all_cone_bounds_hold':all(r['cone_lower_bound_holds'] for r in conflict+sweep if r['cone_bound_applicable']),
      'broadcast_shortcut_worlds':[r['world'] for r in conflict+sweep if not r['cone_bound_applicable'] and not r['cone_lower_bound_holds']],
      'broadcast_world_count':sum(1 for r in conflict+sweep if r['has_broadcast']),
      'all_graph_exact':all(r['graph_abstraction_exact'] for r in conflict+sweep),
      'operator_parameters':['n','rules','supplied_edges','intervention_sites','read_sites','base_state_filter','noise_mask','damage_mask','repair_mask','repair_policy','control','broadcast_source','gate_site'],
      'structural_abstraction_name':'toggle_gate_reachability_graph',
      'structural_abstraction_exact_class':'all admissible finite local Boolean networks with arbitrary event actions, access, filter, masks, broadcast, noise/damage/repair, control and gate parameters'}
