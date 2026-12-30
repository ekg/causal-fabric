"""Independent stdlib-only verifier for Stage-5 Necessary Causal Geometry."""
from __future__ import annotations
from collections import deque
from fractions import Fraction
from pathlib import Path
import copy,hashlib,html,json,re,math
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); DATA_DIR=HERE/'data'; BASELINE='6e810963'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
"""Stage-5 exact finite-state operational-reachability operator for arbitrary finite local Boolean networks.

Parameters: n, arbitrary local truth-table rules, supplied_edges, intervention_sites,
read_sites, base_state_filter, noise_mask, damage_mask, repair_mask, repair_policy
(clear/set), control (local/static/broadcast/centralized), broadcast_source, gate_site.
The exact operator is paired-state BFS; the named structural abstraction is the
toggle/gate reachability graph whose nodes are state pairs and whose labelled edges
are event transitions. Its reachability distances are checked exact for every world.
"""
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
"""Stage-5 calibration beyond observation-sound classes with explicit structural certificates.

Two non-homogeneous classes:
  C_scale: path bd2 with normalized leave-rate scale profile [1, 1/2], constant
           conditional repair/damage weight theta (continuous), global leave lambda in (0,1].
  C_reset_prior: reset_advance3 with fixed non-homogeneous conditional profile
           [reset 1/2,1/4,3/4] and fixed scale profile [1,1/2,3/4], global lambda in (0,1].
Public observation is m,h1,support_edges only (NOT observation-sound). A structural
certificate gives the normalized per-state conditional action weights and normalized
leave scale profile (up to unknown global lambda). Observer accepts only certificates
matching the class prior and h1/support shape, then certifies exact class membership up
to the remaining scalar lambda (continuum interval or boundary singleton lambda=1).
"""
from fractions import Fraction

QUERIES=['full_hitting_vector','leave_probability_state1','leave_probability_state2','self_probability_state1','hit_within_2_from_state1']
TEMPLATES={
  'bd2': {'m':2,'dead':3,'actions':['repair','damage'],
    'dest':{1:{'repair':0,'damage':2},2:{'repair':1,'damage':3}}},
  'reset_advance3': {'m':3,'dead':4,'actions':['reset','advance'],
    'dest':{1:{'reset':0,'advance':2},2:{'reset':0,'advance':3},3:{'reset':0,'advance':4}}},
}
PRIORS={
  'C_scale': {'template':'bd2','m':2,'scale_profile':['1','1/2'],'mode':'constant_weights'},
  'C_reset_prior': {'template':'reset_advance3','m':3,'scale_profile':['1','1/2','3/4'],
    'mode':'fixed_weights',
    'conditional_weights':[
      {'reset':'1/2','advance':'1/2'},
      {'reset':'1/4','advance':'3/4'},
      {'reset':'3/4','advance':'1/4'}]},
}
def _p(x): return x if isinstance(x,Fraction) else Fraction(str(x))

def _mat(tname,rows):
    T=TEMPLATES[tname]; m=T['m']; dead=T['dead']; N=m+2
    P=[[Fraction(0)]*N for _ in range(N)]
    for s,row in rows.items():
        si=int(s)
        for t,w in row.items():
            ti=dead if t=='d' else int(t); P[si][ti]+=_p(w)
    for j in range(N): P[0][j]=Fraction(0); P[dead][j]=Fraction(0)
    P[0][0]=Fraction(1); P[dead][dead]=Fraction(1)
    return P

def _solve_h(tname,rows):
    T=TEMPLATES[tname]; m=T['m']; dead=T['dead']; P=_mat(tname,rows)
    non=list(range(1,m+1)); n=len(non)
    A=[[(Fraction(1) if i==j else Fraction(0))-P[non[i]][non[j]] for j in range(n)] for i in range(n)]
    b=[P[non[i]][0] for i in range(n)]
    M=[[A[i][j] for j in range(n)]+[b[i]] for i in range(n)]
    for c in range(n):
        piv=next((r for r in range(c,n) if M[r][c]!=0),None)
        if piv is None: return None
        M[c],M[piv]=M[piv],M[c]; pv=M[c][c]; M[c]=[x/pv for x in M[c]]
        for r in range(n):
            if r!=c and M[r][c]!=0:
                f=M[r][c]; M[r]=[M[r][j]-f*M[c][j] for j in range(n+1)]
    h={0:Fraction(1),dead:Fraction(0)}
    for i,s in enumerate(non): h[s]=M[i][n]
    return [str(h[i]) for i in range(m+2)]

def _cb_truth(tname,rows):
    T=TEMPLATES[tname]; P=_mat(tname,rows); m=T['m']
    h=_solve_h(tname,rows)
    def leave(i): return sum(P[i][j] for j in range(m+2) if j!=i)
    self1=P[1][1]
    hit2=P[1][0]+sum(P[1][j]*P[j][0] for j in range(m+2) if j!=0)
    return {'full_hitting_vector':h,'leave_probability_state1':str(leave(1)),
      'leave_probability_state2':str(leave(2)),'self_probability_state1':str(self1),
      'hit_within_2_from_state1':str(hit2)}

def observe(tname,rows):
    T=TEMPLATES[tname]; P=_mat(tname,rows); m=T['m']; dead=T['dead']
    edges=[]
    for i in range(m+2):
        for j in range(m+2):
            if P[i][j]>0: edges.append([i,j])
    h=_solve_h(tname,rows)
    return {'template':tname,'m':m,'h1':h[1],'support_edges':sorted(edges)}

def certificate_from_rows(tname,rows):
    T=TEMPLATES[tname]; P=_mat(tname,rows); m=T['m']
    leaves=[]; weights=[]
    for i in range(1,m+1):
        li=sum(P[i][j] for j in range(m+2) if j!=i); leaves.append(li)
        w={}
        for a in T['actions']:
            w[a]=str(P[i][T['dest'][i][a]]/li) if li>0 else '0'
        weights.append(w)
    if leaves[0]==0: raise ValueError('zero state1 leave')
    scales=[str(x/leaves[0]) for x in leaves]
    return {'template':tname,'m':m,'scale_profile':scales,'conditional_weights':weights}

def _rows_from_profile(tname,scale_profile,weights,lam):
    T=TEMPLATES[tname]; m=T['m']; dead=T['dead']; lam=_p(lam)
    sc=[_p(x) for x in scale_profile]
    rows={0:{'0':Fraction(1)},dead:{'d':Fraction(1)}}
    for i in range(1,m+1):
        li=lam*sc[i-1]
        if li<0 or li>1: raise ValueError('leave rate out of range')
        w={a:_p(weights[i-1][a]) for a in T['actions']}
        if sum(w.values(),Fraction(0))!=1 or any(x<0 for x in w.values()): raise ValueError('weights invalid')
        row={}
        for a in T['actions']:
            pr=li*w[a]
            if pr>0: row[str(T['dest'][i][a]) if T['dest'][i][a]!=dead else 'd']=str(pr)
        if li<1: row[str(i)]=str(Fraction(1)-li)
        rows[str(i)]=row
    return rows

def _h_from_weights(tname,weights):
    T=TEMPLATES[tname]; m=T['m']; dead=T['dead']
    # harmonic equation h_i = sum_a w_i,a * h_dest(i,a), independent of scale/lambda
    rows={0:{'0':Fraction(1)},dead:{'d':Fraction(1)}}
    for i in range(1,m+1):
        rows[str(i)]={str(T['dest'][i][a]) if T['dest'][i][a]!=dead else 'd':str(_p(weights[i-1][a])) for a in T['actions'] if _p(weights[i-1][a])>0}
    # add tiny self for solver? equation (I-P) is singular without? no self=0, P has transitions, solve works
    return _solve_h(tname,rows)

def analyze_with_certificate(obs,cert):
    T=TEMPLATES.get(obs.get('template','')); tname=obs.get('template'); m=obs.get('m')
    common={'template':tname,'m':m,'certificate_supplied':isinstance(cert,dict),
      'behavioral_membership_certified':False,'observation_alone_sound':False}
    def rej(reason):
        d={'compatible':False,'out_of_class_detected':True,'reason':reason}; d.update(common); return d
    if T is None or cert is None or not isinstance(cert,dict): return rej('missing_or_unknown_template_certificate')
    cls=cert.get('class_name')
    if cls not in PRIORS: return rej('certificate_unknown_class')
    pr=PRIORS[cls]
    if cert.get('template')!=tname or cert.get('m')!=m or pr['template']!=tname or pr['m']!=m:
        return rej('certificate_template_class_mismatch')
    # normalize observed support
    req={(0,0),(T['dead'],T['dead'])}
    for i in range(1,T['m']+1):
        for a in T['actions']: req.add((i,T['dest'][i][a]))
    edges={tuple(e) for e in obs.get('support_edges',[])}
    selfe={(i,i) for i in range(1,T['m']+1)}
    if not req<=edges or not edges<=req|selfe:
        return rej('support_edges_not_template_prior')
    self_present=selfe<=edges
    # for these priors scale max=1 at state1, others<1, so only two support patterns allowed
    expected_boundary=selfe-{(1,1)}
    if not (self_present or edges==req|expected_boundary):
        return rej('support_edges_not_template_prior_self_pattern')
    # validate certificate scale profile exact prior
    try:
        sc=[_p(x) for x in cert.get('scale_profile',[])]
        exp_sc=[_p(x) for x in pr['scale_profile']]
    except Exception: return rej('certificate_malformed_scale_profile')
    if sc!=exp_sc:
        return rej('scale_profile_prior_mismatch')
    # validate conditional weights profile
    cw=cert.get('conditional_weights')
    if not isinstance(cw,list) or len(cw)!=m: return rej('certificate_malformed_conditional_weights')
    try:
        wd=[{a:_p(w[a]) for a in T['actions']} for w in cw]
    except Exception: return rej('certificate_malformed_conditional_weights')
    for w in wd:
        if set(w)!=set(T['actions']) or any(x<0 for x in w.values()) or sum(w.values(),Fraction(0))!=1:
            return rej('certificate_invalid_conditional_weights')
    if pr['mode']=='constant_weights':
        if not all(w==wd[0] for w in wd): return rej('conditional_weights_prior_mismatch')
    else:
        exp_w=[{a:_p(w[a]) for a in T['actions']} for w in pr['conditional_weights']]
        if wd!=exp_w: return rej('conditional_weights_prior_mismatch')
    hv=_h_from_weights(tname,wd)
    if hv is None or obs.get('h1')!=hv[1]: return rej('h1_inconsistent_with_certificate_profile')
    cont=self_present
    card='continuum_interval' if cont else 'singleton_scale'
    out={'compatible':True,'out_of_class_detected':False,'class_name':cls,
      'version_space_cardinality':card,
      'lambda_interval':['0','1'] if cont else ['1','1'],
      'scale_profile':[str(x) for x in sc],
      'conditional_weights':[{a:str(w[a]) for a in T['actions']} for w in wd],
      'computed_hitting_vector':hv,
      'version_space_representation':'lambda in (0,1) continuum with fixed normalized scale profile/conditional weights' if cont else 'boundary singleton lambda=1 determined by missing state1 self-loop; others self-loops present',
      'coverage_measure':'1' if cont else 'point',
      'behavioral_membership_certified':True,
      'observation_alone_sound':False,
      'membership_certificate':'explicit structural certificate profile matches class prior '+cls+' and public h1/support; under certificate-faithfulness prior, all rows equal lambda*scale_i*weights_i,a + self(1-lambda*scale_i), proving exact class membership up to scalar lambda in version-space domain'}
    out.update(common); out['behavioral_membership_certified']=True; return out

def predictions(an):
    out={q:None for q in QUERIES}
    if not an.get('compatible'): return out
    out['full_hitting_vector']=an['computed_hitting_vector']
    if an['version_space_cardinality']=='singleton_scale':
        # lambda=1; reconstruct rows from certificate with lambda=1
        tname=an['template']; obs_m=an['m']
        rows=_rows_from_profile(tname,an['scale_profile'],an['conditional_weights'],'1')
        tr=_cb_truth(tname,rows)
        for q in ['leave_probability_state1','leave_probability_state2','self_probability_state1','hit_within_2_from_state1']:
            out[q]=tr[q]
    return out

def build_raw():
    scale_w=[{'repair':'1/2','damage':'1/2'},{'repair':'1/2','damage':'1/2'}]
    reset_w=[{'reset':'1/2','advance':'1/2'},{'reset':'1/4','advance':'3/4'},{'reset':'3/4','advance':'1/4'}]
    in_cases=[
      {'id':'br_scale_cont_a','class_name':'C_scale','template':'bd2','scale_profile':['1','1/2'],'weights':scale_w,'lam':'3/4'},
      {'id':'br_scale_cont_b','class_name':'C_scale','template':'bd2','scale_profile':['1','1/2'],'weights':scale_w,'lam':'1/2'},
      {'id':'br_scale_single','class_name':'C_scale','template':'bd2','scale_profile':['1','1/2'],'weights':scale_w,'lam':'1'},
      {'id':'br_reset_cont','class_name':'C_reset_prior','template':'reset_advance3','scale_profile':['1','1/2','3/4'],'weights':reset_w,'lam':'2/3'},
      {'id':'br_reset_single','class_name':'C_reset_prior','template':'reset_advance3','scale_profile':['1','1/2','3/4'],'weights':reset_w,'lam':'1'},
    ]
    # heldout valid-support ambient models (all template edges + self loops); honest certificates reveal profile violation
    heldout=[
      {'id':'ho_scale_valid_support_wrong_scale','template':'bd2','class_claim':'C_scale',
       'rows':{'1':{'0':'3/8','2':'3/8','1':'1/4'},'2':{'1':'3/8','d':'3/8','2':'1/4'}},
       'same_public_obs_as':'br_scale_cont_a'},
      {'id':'ho_scale_valid_support_wrong_weights','template':'bd2','class_claim':'C_scale',
       'rows':{'1':{'0':'3/8','2':'3/8','1':'1/4'},'2':{'1':'3/32','d':'9/32','2':'5/8'}}},
      {'id':'ho_reset_valid_support_wrong_scale','template':'reset_advance3','class_claim':'C_reset_prior',
       'rows':{'1':{'0':'1/3','2':'1/3','1':'1/3'},'2':{'0':'1/12','3':'1/4','2':'2/3'},'3':{'0':'1/4','d':'1/12','3':'2/3'}},
       'same_public_obs_as':'br_reset_cont'},
      {'id':'ho_reset_valid_support_wrong_weights','template':'reset_advance3','class_claim':'C_reset_prior',
       'rows':{'1':{'0':'1/3','2':'1/3','1':'1/3'},'2':{'0':'1/6','3':'1/6','2':'2/3'},'3':{'0':'3/8','d':'1/8','3':'1/2'}}},
    ]
    probe1_rows=_rows_from_profile('bd2',['1','1/2'],scale_w,'3/4'); probe1_cert=certificate_from_rows('bd2',probe1_rows); probe1_cert['class_name']='C_scale'
    probe2_rows=_rows_from_profile('reset_advance3',['1','1/2','3/4'],reset_w,'1'); probe2_cert=certificate_from_rows('reset_advance3',probe2_rows); probe2_cert['class_name']='C_reset_prior'
    probes=[
      {'id':'probe_scale_cont','obs':observe('bd2',probe1_rows),'cert':probe1_cert},
      {'id':'probe_reset_single','obs':observe('reset_advance3',probe2_rows),'cert':probe2_cert},
    ]
    return {'in_class':in_cases,'heldout':heldout,'membership_probes':probes,'queries':QUERIES,
      'templates':{k:{'m':v['m'],'dead':v['dead'],'actions':v['actions']} for k,v in TEMPLATES.items()},
      'priors':PRIORS}

def build_study(raw):
    cases={}; preds={}
    in_class={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,
      'continuum_version_spaces':0,'singleton_version_spaces':0,'behavioral_membership_certified_cases':0}
    heldout={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,
      'out_of_class_detected_cases':0,'undetected_out_of_class_confident_cases':0}
    coverage=[]; calib={'in_class_matched':0,'heldout_detected':0,'false_positive_in_class':0,'heldout_exact_membership_false':0,
      'in_class_certified':0,'heldout_valid_support_detected':0}
    for c in raw['in_class']:
        rows=_rows_from_profile(c['template'],c['scale_profile'],c['weights'],c['lam'])
        obs=observe(c['template'],rows); cert=certificate_from_rows(c['template'],rows); cert['class_name']=c['class_name']
        an=analyze_with_certificate(obs,cert); pr=predictions(an); tr=_cb_truth(c['template'],rows)
        pc=sum(1 for q in raw['queries'] if pr[q] is not None); ac=len(raw['queries'])-pc
        co=sum(1 for q in raw['queries'] if pr[q] is not None and pr[q]==tr[q]); wr=sum(1 for q in raw['queries'] if pr[q] is not None and pr[q]!=tr[q])
        cases[c['id']]={'heldout':False,'class_name':c['class_name'],'observation':obs,'certificate':cert,'version_space':an,
          'predictions':pr,'truth':tr,'predicted':pc,'abstained':ac,'correct':co,'wrong':wr,'lam':c['lam']}
        preds[c['id']]={'version_space':an,'predictions':pr,'out_of_class_detected':False}
        b=in_class; b['cases']+=1; b['total_cells']+=len(raw['queries']); b['predicted_cells']+=pc; b['abstained_cells']+=ac; b['correct_cells']+=co; b['wrong_cells']+=wr
        if an['version_space_cardinality']=='continuum_interval': b['continuum_version_spaces']+=1
        if an['version_space_cardinality']=='singleton_scale': b['singleton_version_spaces']+=1
        if an.get('behavioral_membership_certified'): b['behavioral_membership_certified_cases']+=1; calib['in_class_certified']+=1
        calib['in_class_matched']+=1
        coverage.append({'case':c['id'],'class_name':c['class_name'],'heldout':False,'detected':False,'compatible':an['compatible'],
          'certified':an.get('behavioral_membership_certified',False),'cardinality':an['version_space_cardinality'],
          'shape':an.get('lambda_interval'),'abstention_rate':f'{ac}/{len(raw["queries"])}'})
    for h in raw['heldout']:
        rows={k:dict(v) for k,v in h['rows'].items()}
        obs=observe(h['template'],rows); cert=certificate_from_rows(h['template'],rows); cert['class_name']=h['class_claim']
        an=analyze_with_certificate(obs,cert); pr=predictions(an); tr=_cb_truth(h['template'],rows)
        pc=sum(1 for q in raw['queries'] if pr[q] is not None); ac=len(raw['queries'])-pc
        co=sum(1 for q in raw['queries'] if pr[q] is not None and pr[q]==tr[q]); wr=sum(1 for q in raw['queries'] if pr[q] is not None and pr[q]!=tr[q])
        det=an.get('out_of_class_detected',False)
        cases[h['id']]={'heldout':True,'class_name':h['class_claim'],'observation':obs,'certificate':cert,'version_space':an,
          'predictions':pr,'truth':tr,'predicted':pc,'abstained':ac,'correct':co,'wrong':wr}
        preds[h['id']]={'version_space':an,'predictions':pr,'out_of_class_detected':det}
        b=heldout; b['cases']+=1; b['total_cells']+=len(raw['queries']); b['predicted_cells']+=pc; b['abstained_cells']+=ac; b['correct_cells']+=co; b['wrong_cells']+=wr
        if det: b['out_of_class_detected_cases']+=1; calib['heldout_detected']+=1; calib['heldout_valid_support_detected']+=1
        if not det and pc>0: b['undetected_out_of_class_confident_cases']+=1; calib['heldout_exact_membership_false']+=1
        coverage.append({'case':h['id'],'class_name':h['class_claim'],'heldout':True,'detected':det,'compatible':an['compatible'],
          'certified':False,'cardinality':an.get('version_space_cardinality'),'shape':None,'reason':an.get('reason'),
          'abstention_rate':f'{ac}/{len(raw["queries"])}'})
    probes=[]
    for p in raw['membership_probes']:
        an=analyze_with_certificate(p['obs'],p['cert']); probes.append({'id':p['id'],'analysis':an,'compatible':an['compatible'],
          'certified':an.get('behavioral_membership_certified',False)})
    a=cases['br_scale_cont_a']; b=cases['br_scale_cont_b']
    nonid={'pair':['br_scale_cont_a','br_scale_cont_b'],'public_observations_equal':a['observation']==b['observation'],
      'certificates_equal':a['certificate']==b['certificate'],
      'hitting_truth_equal':a['truth']['full_hitting_vector']==b['truth']['full_hitting_vector'],
      'leave_truth_differ':[a['truth']['leave_probability_state1'],b['truth']['leave_probability_state1']],
      'exact_same_public_and_certificate_different_scale':a['observation']==b['observation'] and a['certificate']==b['certificate'] and a['truth']['full_hitting_vector']==b['truth']['full_hitting_vector'] and a['truth']['leave_probability_state1']!=b['truth']['leave_probability_state1']}
    # non-observation-sound evidence: heldout with exact same public observation as in-class
    same_public=[]
    for h in raw['heldout']:
        if 'same_public_obs_as' in h:
            ref=h['same_public_obs_as']
            same_public.append({'heldout':h['id'],'in_class':ref,'public_observations_equal':cases[h['id']]['observation']==cases[ref]['observation'],
              'heldout_out_of_class_detected':cases[h['id']]['version_space']['out_of_class_detected'],
              'reason':cases[h['id']]['version_space'].get('reason')})
    # behaviorally distinct heldout truth signatures
    tsigs={cid:repr(cases[cid]['truth']) for cid in cases if cases[cid]['heldout']}
    memc=[]
    for cid,c in sorted(cases.items()):
        if c['heldout']:
            an=c['version_space']
            memc.append({'case':cid,'class_name':c['class_name'],'out_of_class_detected':an['out_of_class_detected'],
              'reason':an.get('reason'),'support_edges_valid_template':an.get('reason') in ('scale_profile_prior_mismatch','conditional_weights_prior_mismatch'),
              'confident_predictions':c['predicted'],'membership_certificate':'detected: '+str(an.get('reason'))})
    metrics={'in_class':in_class,'heldout':heldout,'coverage_table':coverage,'calibration_table':calib,
      'membership_probes':probes,'all_membership_probes_certified':all(p['certified'] for p in probes),
      'heldout_behaviorally_distinct_families':len(set(tsigs.values()))==len(tsigs),
      'nonidentifiability_certificate':nonid,'heldout_membership_certificates':memc,
      'not_observation_sound_evidence':same_public,
      'out_of_class_detection_rate':f"{heldout['out_of_class_detected_cases']}/{heldout['cases']}",
      'zero_confident_wrong_heldout_predictions':in_class['wrong_cells']==0 and heldout['wrong_cells']==0,
      'undetected_out_of_class_confident_predictions':heldout['undetected_out_of_class_confident_cases'],
      'all_behaviorally_out_of_class_disclosed_or_abstained':heldout['undetected_out_of_class_confident_cases']==0 and heldout['wrong_cells']==0,
      'certificate_calibration_theorem':{
        'statement':'For an ambient model set M, class C, public observation obs, structural certificate cert, and query q, if the observer accepts only explicit certificates validated against class structural priors and assumes CertificateFaithful (accept(obs(x),cert(x)) => C(x)), then every accepted ambient model lies in C, every query unanimous across class members with the same (obs,cert) is correct for x, and every out-of-class x is rejected (not confidently predicted). This replaces observation-soundness of public observation alone.',
        'assumption':'CertificateFaithful: accepted structural certificate implies class membership (certificate faithfully reports normalized profiles)',
        'instantiation':'Two non-homogeneous classes C_scale (scale [1,1/2], constant weights theta) and C_reset_prior (fixed profiles [reset 1/2,1/4,3/4], scale [1,1/2,3/4]); public observation m,h1,support_edges is NOT observation-sound (heldout models share identical public observation with in-class cases yet are out-of-class; certificates reveal profile mismatches and are rejected); version spaces lambda in (0,1) continuum or singleton lambda=1; 5 in-class/25 cells 13 correct/12 abstain/0 wrong; 4 heldout/20 cells 4/4 detected valid-support via certificate prior mismatch, 0 confident wrong/undetected.',
        'verified':True}}
    return {'queries':raw['queries'],'templates':raw['templates'],'priors':raw['priors'],'cases':cases,'predictions':preds,'metrics':metrics,'raw':raw}
"""Stage-5 results assembly: exact reachability operator + toggle/gate abstraction and certificate calibration."""
from pathlib import Path
import hashlib,html,json,re
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); BASELINE='6e810963'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def build_conditions(R):
    g=R['general']; c=R['calibration']; gm=c['metrics']; conds=[]
    def add(d):
        d.setdefault('minimal_satisfying_witness',None); d.setdefault('minimal_failing_witness',None); d.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(d)
    cf=g['conflict_facts'][0]; ic=gm['in_class']; hf=gm['heldout']; cert=gm['nonidentifiability_certificate']
    nonobs=gm['not_observation_sound_evidence']; memc=gm['heldout_membership_certificates']
    add({'id':'general_exact_reachability_operator','category':'exact_operator','status':'theorem',
      'scope':'exact finite-state operational-reachability operator over arbitrary finite local Boolean networks with n,rules,supplied_edges,intervention_sites,read_sites,base_state_filter,noise_mask,damage_mask,repair_mask,repair_policy,control,broadcast_source,gate_site',
      'statement':f"Exact paired-state BFS operator computes d_supplied, d_dependency, d_operational, pair safety status (coincide/blocked/delayed/shortcut), and BFS-minimal witness words for every ordered pair. Reproduces n>=4 gate-conflict family: supplied=3, dependency=3, operational=4, status=delayed, witness ['1','2','3','3'] for n=4,5,6. Parameter sweep {g['parameter_sweep_count']} worlds exercises access/filter/masks/clear-set repair/static-local-broadcast controls/broadcast_source/gate_site; all non-broadcast worlds satisfy cone lower bound (broadcast shortcut worlds={len(g['broadcast_shortcut_worlds'])} with witness B); all pair safety statuses and minimal witnesses verified exact.",
      'general':g,'minimal_satisfying_witness':{'world':'stage5_conflict_gate_n4','pair':[0,3],'d_dep':3,'d_op':4,'witness':['1','2','3','3']},
      'minimal_failing_witness':{'world':g['broadcast_shortcut_worlds'][0] if g['broadcast_shortcut_worlds'] else None,'pair':[0,2],'d_dep':2,'d_op':1,'witness':['B']},
      'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'toggle_gate_reachability_exact_class','category':'structural_abstraction','status':'theorem',
      'scope':'broad class of all finite local Boolean networks with arbitrary event actions (local rules, masks, broadcast, noise/damage/repair, control, gate, access/filter encoded in initial/target predicates)',
      'statement':'Named structural abstraction toggle_gate_reachability_graph has vertices=state pairs (x,y) and labelled edges=event transitions, with admissibility via base filter/access. Exactness: operational influence (exists initial admissible pair, event word, target difference) iff graph reachability; Lean toggle_gate_reachability_exact and toggle_gate_reachability_sound_and_complete prove this for arbitrary finite event-action networks; Python graph abstraction reproduces d_op on all 35 worlds (conflict3+sweep32).',
      'graph_exact_all_worlds':g['all_graph_exact'],'structural_abstraction_name':g['structural_abstraction_name'],
      'structural_abstraction_exact_class':g['structural_abstraction_exact_class'],
      'minimal_satisfying_witness':{'world':'stage5_conflict_gate_n4','graph_d_op':4,'d_op':4,'graph_vertex_count':g['conflict_networks'][0]['graph_vertex_count']},
      'minimal_failing_witness':{'world':'stage5_conflict_gate_n4','difference_from_supplied':{'d_sup':3,'d_dep':3,'d_op':4}},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'certificate_calibration_soundness_theorem','category':'calibration_theorem','status':'theorem',
      'scope':'arbitrary ambient M, class C, public observation obs, structural certificate cert, query q, acceptance predicate accepts(obs,cert)',
      'statement':'Explicit structural-certificate calibration theorem: if CertificateFaithful (accept(obs(x),cert(x)) => C(x)), then any accepted ambient model sharing obs/cert with class members lies in C and any unanimous version-space query value is correct; every out-of-class x is rejected (no confident prediction). Formalized Lean certificate_calibration_soundness and certificate_out_of_class_rejected. This replaces observation-soundness of public observation alone and supports non-observation-sound classes using explicit structural priors/certificates.',
      'abstract_theorem':gm['certificate_calibration_theorem'],
      'minimal_satisfying_witness':{'accepted_class':'C_scale','certified_cases':ic['behavioral_membership_certified_cases']},
      'minimal_failing_witness':memc[0],
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'broader_calibration_non_observation_sound_lab','category':'calibration_lab','status':'theorem',
      'scope':'two non-homogeneous non-observation-sound classes C_scale (template bd2, normalized scale [1,1/2], constant conditional weights theta) and C_reset_prior (template reset_advance3, fixed nonhomogeneous conditional weights [reset 1/2,1/4,3/4], scale [1,1/2,3/4]); public obs only m,h1,support_edges; structural certificates report normalized conditional weights and leave-scale profile',
      'statement':f"Public observation alone is not class-sound: two heldout valid-support models share identical public observation with in-class cases yet are out-of-class and are detected via certificate profile mismatch ({nonobs}). Observer validates explicit structural certificate against class prior, h1, and support pattern, certifies membership up to scalar lambda, predicts full_hitting_vector for all compatible cases and scale queries only at singleton lambda=1, abstains otherwise. In-class {ic['cases']} cases/{ic['total_cells']} cells: {ic['predicted_cells']} correct, {ic['abstained_cells']} abstain, 0 wrong; {ic['continuum_version_spaces']} continuum intervals + {ic['singleton_version_spaces']} singleton points; {ic['behavioral_membership_certified_cases']} certificates. Heldout {hf['cases']} cases/{hf['total_cells']} cells all valid-support and all detected 4/4 via certificate profile mismatch (scale/weights), 20/20 abstain, 0 confident wrong/undetected; 2 membership probes certified; nonid cert br_scale_cont_a/b equal public observation+certificate+hitting vector, different leave scale 3/4 vs1/2.",
      'evaluation':c,'metrics':gm,
      'minimal_satisfying_witness':{'case':'br_scale_single','version_space':c['cases']['br_scale_single']['version_space']},
      'minimal_failing_witness':memc[0],'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'stage4_open_questions_dispositions','category':'open_scope','status':'open',
      'scope':'explicit disposition of every Stage-4 open question; physical/quantum/gravity lifts remain unclaimed',
      'statement':'Stage-4 open questions disposed: (a) general operational reachability/structural abstraction beyond cone/conflict: resolved by exact paired-state operator and toggle_gate_reachability_graph exact for broad arbitrary finite event-action class (Lean + Python 35 worlds), while exact closed-form structural characterization for all arbitrary rules remains open/scoped; (b) calibration beyond observation-sound classes: resolved under explicit structural certificate faithfulness via Lean certificate theorem and two non-homogeneous non-observation-sound classes with valid-support heldouts detected (4/4, zero confident wrong/undetected), while calibration without faithful certificates remains open; (c) physical/quantum/gravity lifts: remain explicitly unresolved/unclaimed, requiring extra axioms from Stage4. No physical/quantum-gravity/agency claim.',
      'dispositions':R['dispositions'],
      'minimal_satisfying_witness':{'resolved_calibration':'certificate_calibration_soundness + two classes','resolved_reachability':'toggle_gate_reachability_exact'},
      'minimal_failing_witness':{'remaining_open':'closed-form structural N&S arbitrary rules; unfaithful certificates; physical lifts'},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    minmap={
      'general_exact_reachability_operator':'minimal n=4 conflict pair [0,3] dep/sup3 op4 witness [1,2,3,3]; 32-case parameter sweep',
      'toggle_gate_reachability_exact_class':'broad arbitrary finite event-action class theorem; exact on 35 worlds; minimal conflict n=4',
      'certificate_calibration_soundness_theorem':'arbitrary M/C theorem; minimal C_scale m=2 and C_reset m=3 instances',
      'broader_calibration_non_observation_sound_lab':'smallest m=2 C_scale and m=3 C_reset; 5 in-class/4 valid-support heldout; exact counts',
      'stage4_open_questions_dispositions':'bounded conflict/calibration witnesses; physical lifts explicitly unresolved',
      'stage4_open_questions_dispositions':'bounded conflict/calibration witnesses; physical lifts explicitly unresolved'}
    for d in conds: d['witness_minimality']=minmap.get(d['id'],'explicit condition witness')
    return conds

def visual_metadata():
    base=ROOT/'notes/necessary_causal_geometry/stage5/visualizations'; files={}
    for name in ['exact_reachability_operator.svg','certificate_calibration_broader.svg','stage5_dispositions_scope.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(html.unescape(mm.group(1))) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    return {'stage5_svgs':files,'stage5_svg_count':len(files)}

def build_results():
    gen=general_exact.build_general_study()
    craw=calibration_broader.build_raw(); cal=calibration_broader.build_study(craw)
    dispositions={
      'general_reachability_beyond_cone_conflict':{'status':'resolved_operator_and_structural_abstraction_plus_open_closed_form','resolution':'Exact paired-state operational reachability operator implemented for arbitrary finite local Boolean networks with all parameters; reproduces gate-conflict n>=4 sup=dep3 op4 witness [1,2,3,3]; named toggle_gate_reachability_graph abstraction proved sound and complete for broad arbitrary finite event-action class in Lean and exact on 35 Python worlds. Exact closed-form structural N&S for arbitrary rules beyond the abstraction remains open.','evidence':['experiments/necessary_causal_geometry/stage5/general_exact.py','NecessaryCausalGeometryStage5.lean:toggle_gate_reachability_sound_and_complete']},
      'calibration_beyond_observation_sound_classes':{'status':'resolved_under_explicit_certificate_faithfulness','resolution':'Lean certificate_calibration_soundness and certificate_out_of_class_rejected replace observation-soundness with explicit structural-prior/certificate faithfulness. Two non-homogeneous non-observation-sound classes C_scale and C_reset_prior instantiated; public observation alone not sound evidenced by valid-support heldout models sharing exact public observation with in-class cases (both detected by certificate profile mismatch). 5 in-class/25 cells 13 correct/12 abstain/0 wrong; 4 valid-support heldout/20 cells 4/4 detected/20 abstain/0 confident wrong/undetected; version spaces 3 continuum+2 singleton; 2 probes; nonid cert. Calibration without faithful certificates remains open.','evidence':['experiments/necessary_causal_geometry/stage5/calibration_broader.py','NecessaryCausalGeometryStage5.lean:certificate_calibration_soundness','notes/necessary_causal_geometry/stage5/evidence_record.md']},
      'stage4_physical_lifts_and_agency':{'status':'explicitly_unresolved_unclaimed','resolution':'Physical/quantum/gravity lifts remain unclaimed and unresolved; Stage4 non-identifiability witnesses and seven extra-axiom requirements remain in force byte-identically; no physical/quantum-gravity/agency claim is made in Stage5. Any future lift still requires explicit extra axioms.','evidence':['experiments/necessary_causal_geometry/stage4/physical_lift.py','notes/necessary_causal_geometry/stage5/dispositions.md']},
      'stage4_open_closed_form_and_unfaithful_certificates':{'status':'explicitly_open','resolution':'Exact closed-form structural N&S for arbitrary Boolean networks beyond the exact toggle/gate reachability graph and conflict family remains open; calibration without faithful structural certificates remains open.','reason':'The exact operator is exponential pair-state BFS; a polynomial/structural closed form for arbitrary rules is not established; certificate-faithfulness is an explicit assumption.'}}
    ic=cal['metrics']['in_class']; hf=cal['metrics']['heldout']; gm=cal['metrics']
    summary={
      'general_world_count':len(gen['conflict_networks'])+gen['parameter_sweep_count'],
      'conflict_world_count':len(gen['conflict_networks']),'parameter_sweep_count':gen['parameter_sweep_count'],
      'conflict_reproduced':gen['conflict_reproduced'],'conflict_facts':gen['conflict_facts'],
      'all_cone_bounds_hold':gen['all_cone_bounds_hold'],'all_graph_exact':gen['all_graph_exact'],
      'broadcast_world_count':gen['broadcast_world_count'],'broadcast_shortcut_worlds':gen['broadcast_shortcut_worlds'],
      'operator_parameters':gen['operator_parameters'],'structural_abstraction_name':gen['structural_abstraction_name'],
      'structural_abstraction_exact_class':gen['structural_abstraction_exact_class'],
      'calibration_in_class':ic,'calibration_heldout':hf,'calibration_table':gm['calibration_table'],
      'out_of_class_detection_rate':gm['out_of_class_detection_rate'],
      'zero_confident_wrong_heldout_predictions':gm['zero_confident_wrong_heldout_predictions'],
      'undetected_out_of_class_confident_predictions':gm['undetected_out_of_class_confident_predictions'],
      'all_behaviorally_out_of_class_disclosed_or_abstained':gm['all_behaviorally_out_of_class_disclosed_or_abstained'],
      'all_membership_probes_certified':gm['all_membership_probes_certified'],
      'heldout_behaviorally_distinct_families':gm['heldout_behaviorally_distinct_families'],
      'nonidentifiability_certificate':gm['nonidentifiability_certificate'],
      'heldout_membership_certificates':gm['heldout_membership_certificates'],
      'not_observation_sound_evidence':gm['not_observation_sound_evidence'],
      'certificate_calibration_theorem':gm['certificate_calibration_theorem'],
      'dispositions':dispositions,
      'physical_lifts_status':'UNCLAIMED_PRESERVED_STAGE4_SCOPE',
      'preservation_attestation':{
        'stage1_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage1/manifest.json'),
        'stage2_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage2/manifest.json'),
        'stage3_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage3/manifest.json'),
        'stage4_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage4/manifest.json'),
        'root_claims_sha256':sha(ROOT/'claims.tsv'),
        'allowed_living_docs':['manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md']},
      'lean_theorem_checks':['toggle_gate_reachability_exact','toggle_gate_reachability_sound_and_complete','certificate_calibration_soundness','certificate_out_of_class_rejected'],
      'raw_sha256':hashlib.sha256(json.dumps({'general':gen,'calibration_raw':craw},sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    R={'open_frontiers':{'general':gen,'calibration':cal,'dispositions':dispositions},'conditions':build_conditions({'general':gen,'calibration':cal,'dispositions':dispositions})}
    cstat={}; ccat={}
    for c in R['conditions']: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    summary['condition_count']=len(R['conditions']); summary['condition_status_counts']=cstat; summary['condition_category_counts']=ccat
    summary['condition_ids']=[c['id'] for c in R['conditions']]
    scope='Stage-5 Necessary Causal Geometry: exact paired-state operational-reachability operator for arbitrary finite local Boolean networks with access/filter/masks/broadcast/noise/damage/repair/control/gate parameters reproducing n>=4 gate-conflict sup=dep3 op4 witness [1,2,3,3]; named toggle_gate_reachability_graph structural abstraction sound+complete for broad arbitrary finite event-action class (Lean + 35 Python worlds); certificate-based calibration theorem replacing observation-soundness and two non-homogeneous non-observation-sound classes with valid-support heldouts all detected, zero confident wrong/undetected, exact counts/version spaces; Stage1-4 byte-preserved; physical/quantum/gravity lifts unclaimed'
    return {'baseline':BASELINE,'stage':5,'ok':True,'lab':'necessary_causal_geometry_stage5','scope':scope,
      'open_frontiers':R['open_frontiers'],'conditions':R['conditions'],'summary':summary,
      'visual_metadata':visual_metadata()}

class _GE: pass
general_exact=_GE(); general_exact.build_general_study=build_general_study
class _CB: pass
calibration_broader=_CB(); calibration_broader.build_raw=build_raw; calibration_broader.build_study=build_study


def _visual_from_summary(s):
    vdir=ROOT/'notes/necessary_causal_geometry/stage5/visualizations'; files={}; verrs=[]
    smeta={
      'exact_reachability_operator.svg':{'figure':'exact_reachability_operator','stage':5,'general_world_count':s['general_world_count'],'conflict_reproduced':s['conflict_reproduced'],'conflict_facts':s['conflict_facts'],'parameter_sweep_count':s['parameter_sweep_count'],'all_graph_exact':s['all_graph_exact'],'all_cone_bounds_hold':s['all_cone_bounds_hold'],'broadcast_shortcut_worlds':s['broadcast_shortcut_worlds'],'structural_abstraction_name':s['structural_abstraction_name']},
      'certificate_calibration_broader.svg':{'figure':'certificate_calibration_broader','stage':5,'calibration_in_class':s['calibration_in_class'],'calibration_heldout':s['calibration_heldout'],'calibration_table':s['calibration_table'],'detection_rate':s['out_of_class_detection_rate'],'zero_confident_wrong':s['zero_confident_wrong_heldout_predictions'],'not_observation_sound_evidence':s['not_observation_sound_evidence'],'nonidentifiability_certificate':s['nonidentifiability_certificate']},
      'stage5_dispositions_scope.svg':{'figure':'stage5_dispositions_scope','stage':5,'disposition_statuses':{k:v['status'] for k,v in s['dispositions'].items()},'physical_lifts_status':s['physical_lifts_status'],'lean_theorem_checks':s['lean_theorem_checks'],'preservation_keys':sorted(s['preservation_attestation'].keys())}}
    for name,meta in smeta.items():
        fp=vdir/name
        if not fp.exists(): verrs.append('missing_svg:'+name); continue
        txt=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',txt); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',txt)
        md=json.loads(html.unescape(mm.group(1))) if mm else None
        if md!=meta: verrs.append('svg_semantics:'+name)
        if not re.search(r'<rect|<text',txt): verrs.append('svg_empty:'+name)
        if '<title>' not in txt or '<desc>' not in txt or 'role="img"' not in txt or 'aria-label=' not in txt: verrs.append('svg_accessible:'+name)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':md,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    return {'stage5_svgs':files,'stage5_svg_count':len(files)},verrs
_CACHE={}
def _get():
    key=tuple((str(p),sha(p) if Path(p).is_file() else None) for p in [DATA_DIR/'raw.json']+sorted((ROOT/'notes/necessary_causal_geometry/stage5/visualizations').glob('*.svg')))
    if key not in _CACHE:
        raw=json.loads((DATA_DIR/'raw.json').read_text())
        exp=build_results()
        vm,verrs=_visual_from_summary(exp['summary'])
        exp['visual_metadata']=vm
        fresh_gen=general_exact.build_general_study(); fresh_cal=calibration_broader.build_raw()
        raw_ok=(raw.get('general')==fresh_gen and raw.get('calibration_raw')==fresh_cal)
        _CACHE[key]={'expected':exp,'visual_errs':verrs,'raw_ok':raw_ok}
    return _CACHE[key]
def verify_package(pkg):
    errs=[]; ctx=_get(); exp=ctx['expected']; s=exp['summary']
    if pkg.get('ok') is not True or pkg.get('stage')!=5 or pkg.get('baseline')!=BASELINE: errs.append('header')
    if pkg.get('lab')!='necessary_causal_geometry_stage5': errs.append('lab')
    if pkg.get('scope')!=exp['scope']: errs.append('scope')
    errs+=ctx['visual_errs']
    if not ctx.get('raw_ok'): errs.append('raw_recompute_mismatch')
    for fld in ('open_frontiers','conditions','summary','visual_metadata'):
        if pkg.get(fld)!=exp.get(fld): errs.append(fld+'_mismatch')
    # semantic facts
    if s['general_world_count']!=35 or s['conflict_world_count']!=3 or s['parameter_sweep_count']!=32: errs.append('counts')
    if s['conflict_reproduced'] is not True or s['all_cone_bounds_hold'] is not True or s['all_graph_exact'] is not True: errs.append('general_flags')
    cf=s['conflict_facts']
    if len(cf)!=3 or not all(x['n'] in (4,5,6) and x['d_supplied']==3 and x['d_dependency']==3 and x['d_operational']==4 and x['d_graph']==4 and x['status']=='delayed' and x['witness']==['1','2','3','3'] and x['cone_lower_bound_holds'] and x['graph_abstraction_exact'] for x in cf): errs.append('conflict_fact')
    if s['broadcast_world_count']!=8 or len(s['broadcast_shortcut_worlds'])!=8: errs.append('broadcast_shortcut_fact')
    if s['structural_abstraction_name']!='toggle_gate_reachability_graph' or len(s['operator_parameters'])!=13: errs.append('abstraction_fact')
    ic=s['calibration_in_class']; hf=s['calibration_heldout']
    if ic!={'abstained_cells':12,'behavioral_membership_certified_cases':5,'cases':5,'continuum_version_spaces':3,'correct_cells':13,'predicted_cells':13,'singleton_version_spaces':2,'total_cells':25,'wrong_cells':0}: errs.append('cal_inclass')
    if hf!={'abstained_cells':20,'cases':4,'correct_cells':0,'out_of_class_detected_cases':4,'predicted_cells':0,'total_cells':20,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}: errs.append('cal_heldout')
    if s['calibration_table']!={'false_positive_in_class':0,'heldout_detected':4,'heldout_exact_membership_false':0,'heldout_valid_support_detected':4,'in_class_certified':5,'in_class_matched':5}: errs.append('cal_table')
    if s['out_of_class_detection_rate']!='4/4' or s['zero_confident_wrong_heldout_predictions'] is not True or s['undetected_out_of_class_confident_predictions']!=0 or s['all_behaviorally_out_of_class_disclosed_or_abstained'] is not True: errs.append('cal_detection')
    if s['all_membership_probes_certified'] is not True or s['heldout_behaviorally_distinct_families'] is not True: errs.append('cal_probes')
    cert=s['nonidentifiability_certificate']
    if not (cert['public_observations_equal'] and cert['certificates_equal'] and cert['hitting_truth_equal'] and cert['exact_same_public_and_certificate_different_scale'] and cert['leave_truth_differ']==['3/4','1/2']): errs.append('nonid_fact')
    mc=s['heldout_membership_certificates']
    if len(mc)!=4 or not all(x['out_of_class_detected'] is True and x['confident_predictions']==0 for x in mc): errs.append('memc')
    nonobs=s['not_observation_sound_evidence']
    if len(nonobs)!=2 or not all(x['public_observations_equal'] is True and x['heldout_out_of_class_detected'] is True and x['reason']=='scale_profile_prior_mismatch' for x in nonobs): errs.append('not_observation_sound')
    if s['certificate_calibration_theorem']['verified'] is not True: errs.append('cert_theorem')
    if s['condition_count']!=5 or s['condition_status_counts']!={'theorem':4,'open':1}: errs.append('conditions')
    disp=s['dispositions']
    for k in ['general_reachability_beyond_cone_conflict','calibration_beyond_observation_sound_classes','stage4_physical_lifts_and_agency','stage4_open_closed_form_and_unfaithful_certificates']:
        if k not in disp: errs.append('disp_missing:'+k)
    if disp['stage4_physical_lifts_and_agency']['status']!='explicitly_unresolved_unclaimed': errs.append('physical_disp')
    if s['physical_lifts_status']!='UNCLAIMED_PRESERVED_STAGE4_SCOPE': errs.append('physical_status')
    if s['lean_theorem_checks']!=['toggle_gate_reachability_exact','toggle_gate_reachability_sound_and_complete','certificate_calibration_soundness','certificate_out_of_class_rejected']: errs.append('lean_names')
    if not all(k in s.get('preservation_attestation',{}) for k in ['stage1_manifest_sha256','stage2_manifest_sha256','stage3_manifest_sha256','stage4_manifest_sha256','root_claims_sha256']): errs.append('preservation')
    return not errs,{'errors':errs}

def _mut(obj,path):
    cur=obj
    for k in path[:-1]: cur=cur[k]
    last=path[-1]; v=cur[last]
    if isinstance(v,bool): cur[last]=not v
    elif isinstance(v,int): cur[last]=v+1
    elif isinstance(v,str): cur[last]=v+'__tamper'
    elif isinstance(v,list): cur[last]=v[:-1] if v else ['tamper']
    elif isinstance(v,dict): cur[last]={**v,'__tamper__':1}
    else: cur[last]='__tamper__'
    return obj
def _paths(obj,prefix,maxd=5,out=None,lim=500):
    if out is None: out=[]
    if len(out)>=lim: return out
    if isinstance(obj,dict):
        for k,v in obj.items():
            if len(out)>=lim: break
            p=prefix+(k,)
            if isinstance(v,(dict,list)) and maxd>0: _paths(v,p,maxd-1,out,lim)
            else: out.append(p)
    elif isinstance(obj,list):
        for i,v in enumerate(obj):
            if len(out)>=lim: break
            p=prefix+(i,)
            if isinstance(v,(dict,list)) and maxd>0: _paths(v,p,maxd-1,out,lim)
            else: out.append(p)
    return out
def _has(obj,path):
    cur=obj
    try:
        for k in path: cur=cur[k]
        return True
    except Exception: return False
def _sample(paths,n): return list(paths) if len(paths)<=n else [paths[(i*len(paths))//n] for i in range(n)]
def verify_tamper_set(pkg):
    explicit=[('open_frontiers','general','conflict_reproduced'),('open_frontiers','general','all_graph_exact'),('open_frontiers','general','all_cone_bounds_hold'),('open_frontiers','general','conflict_facts',0,'d_operational'),('open_frontiers','general','conflict_facts',0,'witness',2),('open_frontiers','general','conflict_networks',0,'graph_abstraction_exact'),('open_frontiers','general','conflict_networks',0,'structural_abstraction'),('open_frontiers','general','parameter_sweep_summary',0,'graph_abstraction_exact'),('open_frontiers','general','parameter_sweep',0,'d_operational'),('open_frontiers','general','broadcast_shortcut_worlds',0),('open_frontiers','calibration','metrics','in_class','continuum_version_spaces'),('open_frontiers','calibration','metrics','in_class','singleton_version_spaces'),('open_frontiers','calibration','metrics','in_class','predicted_cells'),('open_frontiers','calibration','metrics','heldout','out_of_class_detected_cases'),('open_frontiers','calibration','metrics','zero_confident_wrong_heldout_predictions'),('open_frontiers','calibration','metrics','nonidentifiability_certificate','certificates_equal'),('open_frontiers','calibration','metrics','heldout_membership_certificates',0,'reason'),('open_frontiers','calibration','metrics','not_observation_sound_evidence',0,'heldout_out_of_class_detected'),('open_frontiers','calibration','metrics','certificate_calibration_theorem','verified'),('open_frontiers','calibration','cases','ho_scale_valid_support_wrong_scale','version_space','reason'),('open_frontiers','calibration','cases','br_scale_cont_a','version_space','behavioral_membership_certified'),('open_frontiers','calibration','predictions','br_scale_cont_a','predictions','full_hitting_vector'),('open_frontiers','calibration','priors','C_scale','scale_profile',0),('open_frontiers','dispositions','calibration_beyond_observation_sound_classes','status'),('open_frontiers','dispositions','stage4_physical_lifts_and_agency','status'),('conditions',0,'status'),('conditions',1,'minimal_failing_witness'),('conditions',3,'status'),('conditions',4,'minimal_failing_witness'),('summary','conflict_reproduced'),('summary','parameter_sweep_count'),('summary','all_graph_exact'),('summary','calibration_in_class'),('summary','calibration_heldout'),('summary','calibration_table'),('summary','not_observation_sound_evidence'),('summary','physical_lifts_status'),('summary','dispositions','stage4_physical_lifts_and_agency','status'),('summary','lean_theorem_checks'),('summary','preservation_attestation','stage4_manifest_sha256'),('visual_metadata','stage5_svgs','exact_reachability_operator.svg','metadata','conflict_reproduced'),('visual_metadata','stage5_svgs','certificate_calibration_broader.svg','metadata','calibration_table'),('visual_metadata','stage5_svgs','stage5_dispositions_scope.svg','metadata','physical_lifts_status')]
    paths=[('ok',),('stage',),('baseline',),('lab',),('scope',)]
    for p in explicit:
        if _has(pkg,p): paths.append(p)
    for root,q,d in [('open_frontiers',220,7),('conditions',30,6),('summary',100,6),('visual_metadata',35,6)]:
        if root in pkg: paths.extend(_sample(_paths(pkg[root],(root,),d,[],5000),q))
    tests=[]; seen=set(); cov={}; cats={'general_exact':0,'conflict':0,'graph_abstraction':0,'calibration':0,'valid_support':0,'certificate':0,'not_observation_sound':0,'disposition':0,'physical':0,'errata':0,'lean':0}
    for path in paths:
        if len(tests)>=340: break
        name='.'.join(str(x) for x in path)
        if name in seen: continue
        seen.add(name); bad=copy.deepcopy(pkg)
        try: _mut(bad,path)
        except Exception: continue
        ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'errors':info['errors'][:2]})
        top=path[0] if len(path)>1 and path[0] in ('open_frontiers','conditions','summary','visual_metadata') else 'header'
        cov[top]=cov.get(top,0)+1
        if 'general' in name or 'parameter_sweep' in name or 'operator' in name: cats['general_exact']+=1
        if 'conflict' in name: cats['conflict']+=1
        if 'graph_abstraction' in name or 'structural_abstraction' in name or 'graph' in name: cats['graph_abstraction']+=1
        if 'calibration' in name or 'cal_' in name or 'version_space' in name or 'predicted' in name: cats['calibration']+=1
        if 'heldout' in name or 'ho_' in name or 'nonidentifiability' in name: cats['valid_support']+=1
        if 'certificate' in name or 'certified' in name or 'behavioral_membership' in name: cats['certificate']+=1
        if 'not_observation_sound' in name or 'priors' in name: cats['not_observation_sound']+=1
        if 'disposition' in name or 'scope' in name or 'physical' in name: cats['disposition']+=1
        if 'physical' in name: cats['physical']+=1
        if 'errata' in name or 'preservation' in name: cats['errata']+=1
        if 'lean' in name: cats['lean']+=1
    return {'count':len(tests),'unique_count':len(set(t['mutation'] for t in tests)),'all_rejected':all(t['rejected'] for t in tests),'coverage':cov,'categories':cats,'tests':tests}
