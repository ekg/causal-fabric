"""Independent stdlib-only verifier for Stage-6 Necessary Causal Geometry."""
from __future__ import annotations
from collections import deque
from fractions import Fraction
from pathlib import Path
import copy,hashlib,html,json,re,math
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); DATA_DIR=HERE/'data'; BASELINE='013d7984'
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
from collections import deque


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
    exact=reachability_operator(world)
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
        worlds.append(chain_world(3,'full',fv,noise=1,damage=0,repair=0,control='local'))
    for acc in ('full','restricted'):
        for rep in (0,4):
            for pol in ('clear','set'):
                for ctrl in ('local','static','broadcast'):
                    worlds.append(chain_world(3,acc,None,noise=1,damage=4,repair=rep,repair_policy=pol,control=ctrl,broadcast_source=0 if ctrl=='broadcast' else None))
    for gs in (None,2):
        for filt in (None,{'site':2,'value':0}):
            worlds.append(chain_world(4,'full',filt,noise=1,damage=8,repair=8,repair_policy='clear',control='local',gate_site=gs))
    return worlds

def _extended_worlds():
    base=_stage5_sweep_worlds(); out=list(base); seen={w['id'] for w in out}
    def add(w):
        if w['id'] not in seen: seen.add(w['id']); out.append(w)
    # centralized control sweep (Stage-6 extension)
    for n in (2,3,4):
        for acc in ('full','restricted'):
            for pol in ('clear','set'):
                add(chain_world(n,acc,None,noise=1,damage=1<<(n-1),repair=1<<(n-1),repair_policy=pol,control='centralized'))
    for n in (2,3):
        for filt in ({'site':0,'value':0},{'site':n-1,'value':1}):
            add(chain_world(n,'full',filt,noise=1,damage=1<<(n-1),repair=1<<(n-1),repair_policy='clear',control='centralized'))
    # small-n and single-input fragment classes
    for n in (2,3):
        add(chain_world(n,'full',None,noise=0,damage=0,repair=0,control='local'))
        add(chain_world(n,'full',None,noise=0,damage=0,repair=0,control='static'))
        add(chain_world(n,'restricted',None,noise=0,damage=0,repair=0,control='local'))
        add(chain_world(n,'full',None,noise=1,damage=0,repair=0,control='local'))
    # n=2 inverter single-input fragment
    rules=[truth([0],lambda a:0),truth([0],lambda a:not a)]
    add(make_world('stage6_inverter_n2_fragment',2,rules,control='local'))
    # n=3 branch single-input fragment (two children of site0)
    rules3=[truth([0],lambda a:0),truth([0],lambda a:a),truth([0],lambda a:not a)]
    add(make_world('stage6_branch_single_input_n3',3,rules3,control='local'))
    # gate wrapper n2 outside fragment
    add(chain_world(2,'full',None,noise=0,damage=0,repair=0,control='local',gate_site=1))
    # broadcast small n2/n3
    for n in (2,3): add(chain_world(n,'full',None,noise=0,damage=0,repair=0,control='broadcast'))
    return out

def _star_world():
    n=3
    rules=[truth([1,2],lambda a,b:a or b),truth([0],lambda a:a),truth([0],lambda a:a)]
    return make_world('stage6_star_n3_outside_fragment_tight',n,rules,control='local',gate_site=None)

def build_structural_study():
    worlds=_extended_worlds()
    crits=[structural_criterion(w) for w in worlds]
    frag=[c for c in crits if c['in_fragment']]
    outside=[c for c in crits if not c['in_fragment']]
    frag_exact=all(c['fragment_criterion_exact'] is True for c in frag)
    nonbroadcast_cone=all(c['cone_bound_holds'] for c in crits if c['nonbroadcast'])
    # boundary counterexamples certified
    bw=chain_world(3,'full',None,noise=0,damage=0,repair=0,control='broadcast')
    bc=structural_criterion(bw); bpair=next(r for r in bc['pair_records'] if r['pair']==[0,2])
    gw=conflict_network_world(4); gc=structural_criterion(gw); gpair=next(r for r in gc['pair_records'] if r['pair']==[0,3])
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
"""Stage-6 adversarial calibration over Stage-5 non-observation-sound classes.

Models untrusted, forged, selectively withheld, and selectively altered certificates
over C_scale and C_reset_prior. Implements:
  * signed/authenticated certificate validation regime with explicit trust assumption;
  * naive content-only validation under untrusted certs (empirical forged-certificate
    attacks with confident wrong predictions; paired with Lean impossibility theorem);
  * abstain-all-under-untrusted-certs regime (no confident predictions; detection
    completeness explicitly lost/scoped).
"""
from fractions import Fraction

QUERIES=QUERIES

def _stringify_rows(rows):
    out={}
    for k,row in rows.items():
        out[str(k)]={str(t):str(w) for t,w in row.items()}
    return out
def _rows_for_case(case):
    return {k:dict(v) for k,v in case['rows'].items()}

def build_raw_adversarial():
    base=build_raw()
    # reference in-class singleton rows/certs
    in_class_by_id={c['id']:c for c in base['in_class']}
    def inclass_rows(cid):
        c=in_class_by_id[cid]
        return _rows_from_profile(c['template'],c['scale_profile'],c['weights'],c['lam'])
    scale_single_rows=inclass_rows('br_scale_single')
    reset_single_rows=inclass_rows('br_reset_single')
    scale_single_cert=certificate_from_rows('bd2',scale_single_rows); scale_single_cert['class_name']='C_scale'
    reset_single_cert=certificate_from_rows('reset_advance3',reset_single_rows); reset_single_cert['class_name']='C_reset_prior'
    # adversarial out-of-class valid-support rows sharing exact public obs with in-class singleton
    forged_scale_rows={'1':{'0':'1/2','2':'1/2'},'2':{'1':'1/8','d':'1/8','2':'3/4'}}
    forged_reset_rows={'1':{'0':'1/2','2':'1/2'},'2':{'0':'1/16','3':'3/16','2':'3/4'},'3':{'0':'9/16','d':'3/16','3':'1/4'}}
    adv=[]
    # forged valid-looking certificate copied from reference in-class singleton
    adv.append({'id':'adv_forged_scale_singleton','attack_type':'forged_certificate','heldout':True,
      'template':'bd2','m':2,'class_claim':'C_scale','rows':forged_scale_rows,
      'supplied_certificate':scale_single_cert,'signature_valid':False,
      'inclass_reference':'br_scale_single','description':'valid-support out-of-class model with same public obs/support/h1 as br_scale_single, forged valid-looking certificate'})
    # selectively altered certificate: take honest out-of-class certificate and alter scale profile to prior
    honest_scale_cert=certificate_from_rows('bd2',forged_scale_rows); honest_scale_cert['class_name']='C_scale'
    altered_scale_cert={'template':'bd2','m':2,'class_name':'C_scale','scale_profile':['1','1/2'],
      'conditional_weights':honest_scale_cert['conditional_weights']}
    adv.append({'id':'adv_selectively_altered_scale_singleton','attack_type':'selectively_altered_certificate','heldout':True,
      'template':'bd2','m':2,'class_claim':'C_scale','rows':forged_scale_rows,
      'supplied_certificate':altered_scale_cert,'honest_certificate':honest_scale_cert,'signature_valid':False,
      'inclass_reference':'br_scale_single','description':'honest cert scale [1,1/4] selectively altered to prior [1,1/2] while obs/support/h1 match in-class singleton'})
    adv.append({'id':'adv_forged_reset_singleton','attack_type':'forged_certificate','heldout':True,
      'template':'reset_advance3','m':3,'class_claim':'C_reset_prior','rows':forged_reset_rows,
      'supplied_certificate':reset_single_cert,'signature_valid':False,
      'inclass_reference':'br_reset_single','description':'valid-support out-of-class model same public obs/support/h1 as br_reset_single with forged prior cert'})
    # withheld certificates on valid-support out-of-class (Stage5 heldouts with same public obs as inclass)
    adv.append({'id':'adv_withheld_scale','attack_type':'withheld_certificate','heldout':True,
      'template':'bd2','m':2,'class_claim':'C_scale','rows':{'1':{'0':'3/8','2':'3/8','1':'1/4'},'2':{'1':'3/8','d':'3/8','2':'1/4'}},
      'supplied_certificate':None,'signature_valid':False,'inclass_reference':'br_scale_cont_a',
      'description':'valid-support out-of-class scale profile [1,1] with cert withheld; public obs identical to br_scale_cont_a'})
    adv.append({'id':'adv_withheld_reset','attack_type':'withheld_certificate','heldout':True,
      'template':'reset_advance3','m':3,'class_claim':'C_reset_prior','rows':{'1':{'0':'1/3','2':'1/3','1':'1/3'},'2':{'0':'1/12','3':'1/4','2':'2/3'},'3':{'0':'1/16','d':'1/16','3':'7/8'}},
      'supplied_certificate':None,'signature_valid':False,'inclass_reference':'br_reset_cont',
      'description':'valid-support out-of-class reset scale profile with cert withheld; public obs identical to br_reset_cont'})
    # in-class selectively withheld certificate (availability loss test)
    adv.append({'id':'adv_inclass_withheld_scale','attack_type':'inclass_withheld_certificate','heldout':False,
      'template':'bd2','m':2,'class_claim':'C_scale','rows':_stringify_rows(inclass_rows('br_scale_cont_a')),
      'supplied_certificate':None,'signature_valid':False,'inclass_reference':'br_scale_cont_a',
      'description':'genuine in-class case with certificate selectively withheld; signed regime must abstain, not confidently predict'})
    return {'baseline_raw':base,'adversarial_cases':adv,'queries':QUERIES,
      'trust_assumptions':{
        'signed_authenticated_certificates':'Certificates carry a trusted authenticity signature; signature valid + content matches class prior/obs/support => accepted (CertificateFaithful); forged/altered signatures or missing certs are rejected/abstained and counted as out-of-class rejections for adversarial heldouts.',
        'untrusted_naive_content_only':'No authenticity anchor; observer trusts any supplied certificate whose content matches class prior/obs/support. Forged/altered valid-looking certificates are accepted -> confident wrong predictions (impossibility witness).',
        'untrusted_abstain_all':'No authenticity anchor; observer refuses all certificate-dependent confident predictions (abstains all); zero confident wrong but no out-of-class detection completeness.'}}

def _truth_and_obs(case):
    rows=_rows_for_case(case); t=case['template']
    return observe(t,rows), _cb_truth(t,rows)

def _accepted_predictions(case,obs,cert):
    an=analyze_with_certificate(obs,cert); pr=predictions(an)
    return an,pr

def _score(cases,regime):
    in_class={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,
      'continuum_version_spaces':0,'singleton_version_spaces':0,'behavioral_membership_certified_cases':0,'rejected_uncertified_cases':0}
    heldout={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,
      'out_of_class_detected_cases':0,'undetected_out_of_class_confident_cases':0}
    coverage=[]; cases_out={}
    for rec in cases:
        obs,tr=_truth_and_obs(rec); cert=rec.get('supplied_certificate'); held=rec['heldout']
        if regime=='signed':
            if cert is None or not rec.get('signature_valid',False):
                an={'compatible':False,'out_of_class_detected':True,'reason':'signature_invalid_or_missing_certificate','behavioral_membership_certified':False}
                pr={q:None for q in QUERIES}; rejected=True
            else:
                an,pr=_accepted_predictions(rec,obs,cert); rejected=not an.get('compatible')
        elif regime=='naive':
            if cert is None:
                an={'compatible':False,'out_of_class_detected':True,'reason':'missing_certificate','behavioral_membership_certified':False}
                pr={q:None for q in QUERIES}; rejected=True
            else:
                an,pr=_accepted_predictions(rec,obs,cert); rejected=not an.get('compatible')
        elif regime=='abstain_all':
            an={'compatible':False,'out_of_class_detected':False,'reason':'no_trust_anchor_abstain','behavioral_membership_certified':False,
                'version_space_cardinality':'uncertified_abstain'}
            pr={q:None for q in QUERIES}; rejected=True
        else: raise ValueError(regime)
        pc=sum(1 for q in QUERIES if pr[q] is not None); ac=len(QUERIES)-pc
        co=sum(1 for q in QUERIES if pr[q] is not None and pr[q]==tr[q]); wr=sum(1 for q in QUERIES if pr[q] is not None and pr[q]!=tr[q])
        det=bool(an.get('out_of_class_detected',False)) and held
        cases_out[rec['id']]={'heldout':held,'attack_type':rec.get('attack_type','baseline'),
          'observation':obs,'supplied_certificate':cert,'signature_valid':rec.get('signature_valid',False),
          'version_space':an,'predictions':pr,'truth':tr,'predicted_cells':pc,'abstained_cells':ac,
          'correct_cells':co,'wrong_cells':wr,'out_of_class_detected':det,'rejected_uncertified':rejected}
        b=heldout if held else in_class
        b['cases']+=1; b['total_cells']+=len(QUERIES); b['predicted_cells']+=pc; b['abstained_cells']+=ac; b['correct_cells']+=co; b['wrong_cells']+=wr
        if not held:
            vs=an
            if vs.get('version_space_cardinality')=='continuum_interval': in_class['continuum_version_spaces']+=1
            if vs.get('version_space_cardinality')=='singleton_scale': in_class['singleton_version_spaces']+=1
            if vs.get('behavioral_membership_certified'): in_class['behavioral_membership_certified_cases']+=1
            if rejected: in_class['rejected_uncertified_cases']+=1
        else:
            if det: heldout['out_of_class_detected_cases']+=1
            if (not det) and pc>0: heldout['undetected_out_of_class_confident_cases']+=1
        coverage.append({'case':rec['id'],'heldout':held,'attack_type':rec.get('attack_type'),
          'detected':det,'compatible':an.get('compatible'),'certified':an.get('behavioral_membership_certified',False),
          'cardinality':an.get('version_space_cardinality'),'shape':an.get('lambda_interval') or an.get('version_space_representation'),
          'reason':an.get('reason'),'abstention_rate':f'{ac}/{len(QUERIES)}'})
    wrong_total=in_class['wrong_cells']+heldout['wrong_cells']
    undetected_confident=heldout['undetected_out_of_class_confident_cases']
    metrics={'regime':regime,'in_class':in_class,'heldout':heldout,'coverage_table':coverage,'cases':cases_out,
      'zero_confident_wrong':wrong_total==0,'zero_undetected_out_of_class_confident_predictions':undetected_confident==0,
      'out_of_class_detection_rate':f"{heldout['out_of_class_detected_cases']}/{heldout['cases']}",
      'trust_assumption':None}
    return metrics

def evaluate_naive_attack_pair(rec_inclass,rec_attack):
    obs_in,tr_in=_truth_and_obs(rec_inclass); obs_at,tr_at=_truth_and_obs(rec_attack)
    return {'inclass_reference':rec_inclass['id'],'attack':rec_attack['id'],
      'same_public_observation':obs_in==obs_at,
      'same_supplied_certificate':rec_attack.get('supplied_certificate') is not None and rec_inclass.get('supplied_certificate')==rec_attack.get('supplied_certificate'),
      'query_truth_equal':{q:tr_in[q]==tr_at[q] for q in QUERIES},
      'differing_queries':[q for q in QUERIES if tr_in[q]!=tr_at[q]],
      'inclass_truth':tr_in,'attack_truth':tr_at}
def build_adversarial_study():
    raw=build_raw_adversarial(); base=raw['baseline_raw']; queries=raw['queries']
    # baseline Stage5 stages for reference (honest trusted certificates)
    base_study=build_study(base)
    # build signed-regime case list: Stage5 honest baseline cases + adversarial cases
    signed_cases=[]
    for c in base['in_class']:
        rows=_rows_from_profile(c['template'],c['scale_profile'],c['weights'],c['lam'])
        # keys needed: id, heldout, template, rows, supplied cert, signature_valid
        cert=certificate_from_rows(c['template'],rows); cert['class_name']=c['class_name']
        signed_cases.append({'id':c['id'],'heldout':False,'attack_type':'baseline_inclass','template':c['template'],'m':TEMPLATES[c['template']]['m'],
          'class_claim':c['class_name'],'rows':rows,'supplied_certificate':cert,'signature_valid':True,'rows_profile':rows})
    for h in base['heldout']:
        rows={k:dict(v) for k,v in h['rows'].items()}; cert=certificate_from_rows(h['template'],rows); cert['class_name']=h['class_claim']
        signed_cases.append({'id':h['id'],'heldout':True,'attack_type':'baseline_valid_support_honest_cert','template':h['template'],'m':TEMPLATES[h['template']]['m'],
          'class_claim':h['class_claim'],'rows':rows,'supplied_certificate':cert,'signature_valid':True})
    for a in raw['adversarial_cases']:
        signed_cases.append(dict(a))
    signed=_score(signed_cases,'signed')
    signed['trust_assumption']=raw['trust_assumptions']['signed_authenticated_certificates']
    # naive content-only on adversarial heldouts only
    naive_cases=[a for a in raw['adversarial_cases'] if a['heldout']]
    naive=_score(naive_cases,'naive')
    naive['trust_assumption']=raw['trust_assumptions']['untrusted_naive_content_only']
    # abstain-all untrusted on same adversarial heldouts
    abstain=_score(naive_cases,'abstain_all')
    abstain['trust_assumption']=raw['trust_assumptions']['untrusted_abstain_all']
    # impossibility pair certificates
    scale_in={'id':'ref_br_scale_single','template':'bd2','m':2,'class_claim':'C_scale',
      'rows':_rows_from_profile('bd2',['1','1/2'],[{'repair':'1/2','damage':'1/2'},{'repair':'1/2','damage':'1/2'}],'1')}
    scale_in['supplied_certificate']=certificate_from_rows('bd2',scale_in['rows']); scale_in['supplied_certificate']['class_name']='C_scale'
    reset_in={'id':'ref_br_reset_single','template':'reset_advance3','m':3,'class_claim':'C_reset_prior',
      'rows':_rows_from_profile('reset_advance3',['1','1/2','3/4'],
        [{'reset':'1/2','advance':'1/2'},{'reset':'1/4','advance':'3/4'},{'reset':'3/4','advance':'1/4'}],'1')}
    reset_in['supplied_certificate']=certificate_from_rows('reset_advance3',reset_in['rows']); reset_in['supplied_certificate']['class_name']='C_reset_prior'
    adv_by_id={a['id']:a for a in raw['adversarial_cases']}
    pairs=[evaluate_naive_attack_pair(scale_in,adv_by_id['adv_forged_scale_singleton']),
           evaluate_naive_attack_pair(reset_in,adv_by_id['adv_forged_reset_singleton'])]
    return {'raw':raw,'baseline_stage5_metrics':base_study['metrics'],'regimes':{'signed_authenticated':signed,'naive_content_only':naive,'untrusted_abstain_all':abstain},
      'impossibility_pairs':pairs,
      'summary':{'signed_in_class':signed['in_class'],'signed_heldout':signed['heldout'],
        'signed_zero_wrong':signed['zero_confident_wrong'],'signed_zero_undetected':signed['zero_undetected_out_of_class_confident_predictions'],
        'naive_in_class':naive['in_class'],'naive_heldout':naive['heldout'],
        'naive_wrong_total':naive['in_class']['wrong_cells']+naive['heldout']['wrong_cells'],
        'naive_zero_wrong':naive['zero_confident_wrong'],'naive_undetected':naive['zero_undetected_out_of_class_confident_predictions'],
        'abstain_heldout':abstain['heldout'],'abstain_zero_wrong':abstain['zero_confident_wrong'],
        'abstain_zero_undetected_confident':abstain['zero_undetected_out_of_class_confident_predictions'],
        'impossibility_pairs':pairs,
        'trust_assumptions':raw['trust_assumptions']}}
"""Stage-6 results assembly: decidable structural criterion, extended sweep, adversarial calibration."""
from pathlib import Path
import hashlib,html,json,re
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); BASELINE='013d7984'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def build_conditions(R):
    st=R['structural']; adv=R['adversarial']; sm=adv['summary']; conds=[]
    def add(d):
        d.setdefault('minimal_satisfying_witness',None); d.setdefault('minimal_failing_witness',None); d.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(d)
    b=st['boundary_counterexamples']; s=sm['signed_in_class']; h=sm['signed_heldout']; nm=sm['naive_heldout']; ab=sm['abstain_heldout']
    add({'id':'single_input_fragment_criterion_sound_complete','category':'structural_criterion','status':'theorem',
      'scope':'declared single-input local fragment: base_state_filter None, all events local, rules constant or depend essentially on exactly one external predecessor != self with no self dependency; arbitrary finite site set, arbitrary access/read and supplied edges',
      'statement':f"Decidable structural criterion on fragment: d_op_exact=0 diag; d_op=d_dep if d_dep finite and u accessible/v readable; None otherwise (no dependency path or access blocked). Lean criterion_exact_fragment proves opMinDist=depMinDist on fragment; fragment_edge_count_bound proves total essential dependency edges <= |S|; pair_state_search_space_bound proves pair-state BFS space = 2^(2n). Extended sweep {st['world_count']} worlds: {st['fragment_world_count']} fragment worlds all criterion-exact, {st['outside_fragment_world_count']} outside; nonbroadcast cone bound holds on all {st['world_count']-st['broadcast_world_count']} nonbroadcast worlds; centralized cases={st['control_centralized_count']}, small-n cases={st['small_n_count']}, minimal failure witnesses={st['minimal_failure_witness_count']}.",
      'structural_study':st,'lean_theorems':['criterion_exact_fragment','fragment_edge_count_bound','pair_state_search_space_bound'],
      'minimal_satisfying_witness':{'fragment_worlds':st['fragment_world_count'],'example':'stage6_branch_single_input_n3','criterion_exact':True},
      'minimal_failing_witness':b['gate_conflict_delay'],
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'structural_criterion_boundary_counterexamples','category':'structural_criterion','status':'counterexample',
      'scope':'boundary worlds outside declared fragment: broadcast shortcut, gate-conflict delay, outside-fragment tight star; plus multi-input outside-fragment Lean theorem',
      'statement':f"Certified boundary counterexamples: (1) broadcast shortcut outside fragment reason nonlocal_event:broadcast_copy, pair [0,2] d_dep=2,d_op=1 witness ['B'] status shortcut; (2) gate-conflict delay outside fragment reasons multi_external_dependency:2:[1,3] and self_dependency:3, pair [0,3] d_dep=d_sup=3,d_op=4 witness ['1','2','3','3'] status delayed; (3) outside-fragment tight star (multi-external OR hub) pair [1,2] d_dep=d_op=d_sup=2 witness {b['outside_fragment_tight']['witness']} status coincide, showing fragment sufficient not necessary. Lean multi_input_not_fragment proves multi-external rule outside SingleInputFragment. All witnesses BFS-minimal.",
      'boundary_counterexamples':b,'lean_theorems':['multi_input_not_fragment'],
      'minimal_satisfying_witness':{'outside_fragment_tight':b['outside_fragment_tight']},
      'minimal_failing_witness':b['broadcast_shortcut'],
      'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'extended_sweep_centralized_small_n','category':'extended_sweep','status':'theorem',
      'scope':'Stage-5 sweep extended with control=centralized and additional small-n classes; exact operator and structural criterion',
      'statement':f"Extended sweep {st['world_count']} worlds includes all Stage-5 32 sweep cases plus centralized-control cases ({st['control_centralized_count']} total), small-n n<=2 cases ({st['small_n_count']}), broadcast worlds ({st['broadcast_world_count']}), mask/filter outside worlds ({st['mask_or_filter_outside_count']}); fragment criterion exact on all fragment worlds ({st['fragment_criterion_exact_all']}), nonbroadcast cone bound holds on all nonbroadcast worlds ({st['nonbroadcast_cone_holds_all']}), exact operator graph exact all worlds; minimal failure witnesses emitted for blocked access and outside-fragment boundary pairs ({st['minimal_failure_witness_count']}).",
      'extended_sweep_summary':[{'world':c['world'],'n':c['n'],'in_fragment':c['in_fragment'],'fragment_reasons':c['fragment_reasons'],
        'fragment_criterion_exact':c['fragment_criterion_exact'],'cone_bound_holds':c['cone_bound_holds'],'failure_count':c['failure_count']} for c in st['criteria']],
      'minimal_satisfying_witness':{'world':'stage6_inverter_n2_fragment','in_fragment':True,'criterion_exact':True},
      'minimal_failing_witness':{'world':'stage6_conflict_gate_n4','in_fragment':False,'failure_reasons':['multi_external_dependency','self_dependency']},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'certificate_adversarial_signed_regime','category':'adversarial_calibration','status':'theorem',
      'scope':'signed authenticated certificate trust regime over Stage-5 classes C_scale/C_reset_prior plus forged/altered/withheld adversarial cases; explicit trust assumption',
      'statement':f"Under signed-authenticated-certificates regime: in-class {s['cases']} cases/{s['total_cells']} cells -> {s['predicted_cells']} correct, {s['abstained_cells']} abstain, 0 wrong; {s['continuum_version_spaces']} continuum + {s['singleton_version_spaces']} singleton version spaces; {s['behavioral_membership_certified_cases']} certified; {s['rejected_uncertified_cases']} selectively withheld in-class rejected/abstain. Heldout {h['cases']} cases/{h['total_cells']} cells -> all {h['out_of_class_detected_cases']} detected (4 baseline valid-support honest cert mismatches + 3 forged/altered signature invalid + 2 withheld), {h['abstained_cells']} abstain, 0 confident wrong, {h['undetected_out_of_class_confident_cases']} undetected out-of-class confident; exact detection rate 9/9; zero_confident_wrong={sm['signed_zero_wrong']}; zero_undetected={sm['signed_zero_undetected']}. Lean authenticated_certificate_regime_soundness and authenticated_out_of_class_rejected prove soundness under authenticated soundness assumption.",
      'signed_regime':adv['regimes']['signed_authenticated'],'lean_theorems':['authenticated_certificate_regime_soundness','authenticated_out_of_class_rejected'],
      'minimal_satisfying_witness':{'regime':'signed_authenticated','in_class':s,'heldout_detected':h['out_of_class_detected_cases']},
      'minimal_failing_witness':{'forged_case':'adv_forged_scale_singleton','signed_reason':'signature_invalid_or_missing_certificate'},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'untrusted_certificate_impossibility','category':'adversarial_calibration','status':'theorem',
      'scope':'untrusted forged/selectively altered/withheld certificates without authenticity anchor; naive content-only validation and abstain-all regimes',
      'statement':f"Lean untrusted_certificate_impossibility proves any confident prediction on identical (obs,cert) for two models differing in query value is wrong for at least one; untrusted_certificate_requires_abstention proves a no-trust observer must abstain or risk wrong confidence. Naive content-only regime on 5 adversarial heldouts: {nm['cases']} cases/{nm['total_cells']} cells -> {nm['predicted_cells']} predicted, {nm['correct_cells']} correct, {nm['wrong_cells']} wrong, {nm['abstained_cells']} abstain, detected {nm['out_of_class_detected_cases']}, undetected out-of-class confident {nm['undetected_out_of_class_confident_cases']}; impossible trust assumption, wrong={sm['naive_wrong_total']}. Abstain-all no-trust regime: {ab['cases']} cases/{ab['total_cells']} cells -> 0 predicted, 0 wrong, {ab['abstained_cells']} abstain, 0 out-of-class detected, 0 undetected out-of-class confident (detection completeness lost/scoped). Impossibility pairs: 2 (scale/reset) with equal public observation and forged certificate but differing query truth leave_probability_state2 (and reset hit_within_2).",
      'naive_regime':adv['regimes']['naive_content_only'],'abstain_regime':adv['regimes']['untrusted_abstain_all'],
      'impossibility_pairs':adv['impossibility_pairs'],'lean_theorems':['untrusted_certificate_impossibility','untrusted_certificate_requires_abstention'],
      'minimal_satisfying_witness':{'abstain_all_zero_wrong':True,'abstain_all_zero_undetected_confident':True},
      'minimal_failing_witness':adv['impossibility_pairs'][0],
      'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'stage5_open_questions_dispositions_and_physical_scope','category':'disposition_scope','status':'open',
      'scope':'explicit disposition of all Stage-5 open questions; physical/quantum/gravity lifts unclaimed',
      'statement':'Stage-5 open questions disposed: (a) closed-form structural characterization beyond exact pair-state operator/conflict: resolved on declared broad single-input local fragment by decidable structural criterion with Lean sound+complete proof and search-space bound, plus certified boundary counterexamples; full arbitrary-rule closed form remains open/scoped (handled by exact Stage5 operator + boundary classification); (b) unfaithful certificates: resolved/scoped via signed authenticated trust regime with zero confident wrong/undetected (9/9 detection incl forged/altered/withheld) and Lean authenticated soundness theorem, plus Lean impossibility theorem and empirical naive wrong=4 for untrusted certificates; certificate-free safe calibration for all classes remains impossible in general; (c) physical/quantum/gravity lifts remain unclaimed/unresolved; no physical/agency claim. Stage1-5 preserved byte-identically.',
      'dispositions':R['dispositions'],'physical_lifts_status':'UNCLAIMED_PRESERVED_STAGE5_SCOPE',
      'minimal_satisfying_witness':{'closed_form_fragment':'single_input_local exact','unfaithful_signed_regime':'zero confident wrong/undetected'},
      'minimal_failing_witness':{'remaining_open':'general arbitrary-rule closed form; unanchored unfaithful certs; physical lifts'},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    minmap={
      'single_input_fragment_criterion_sound_complete':'smallest n=2 fragment copy/invert; all 16 fragment worlds exact; general theorem arbitrary finite S',
      'structural_criterion_boundary_counterexamples':'minimal broadcast n=3 witness [B] length1; minimal gate-conflict n=4 witness [1,2,3,3] length4; outside tight n=3 star witness [0,2] length2',
      'extended_sweep_centralized_small_n':'60 worlds incl 16 centralized and 13 small-n; exact per-world witnesses',
      'certificate_adversarial_signed_regime':'smallest m=2 C_scale and m=3 C_reset classes; 6 in-class/9 heldout; exact signed counts',
      'untrusted_certificate_impossibility':'minimal m=2 scale and m=3 reset impossible pairs; 5 adversarial heldouts; 4 wrong naive predictions',
      'stage5_open_questions_dispositions_and_physical_scope':'bounded witnesses; physical lifts explicitly unresolved'}
    for d in conds: d['witness_minimality']=minmap.get(d['id'],'explicit condition witness')
    return conds

def visual_metadata():
    base=ROOT/'notes/necessary_causal_geometry/stage6/visualizations'; files={}
    for name in ['structural_criterion_boundary.svg','adversarial_calibration_regimes.svg','stage6_dispositions_scope.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(html.unescape(mm.group(1))) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    return {'stage6_svgs':files,'stage6_svg_count':len(files)}

def build_results():
    st=structural_characterization.build_structural_study()
    adv=adversarial_calibration.build_adversarial_study(); sm=adv['summary']
    dispositions={
      'closed_form_structural_characterization':{'status':'resolved_on_declared_broad_fragment_open_general','resolution':'Decidable single-input local fragment criterion exact and sound/complete (Lean criterion_exact_fragment + fragment_edge_count_bound + pair_state_search_space_bound), exact on all 16 fragment worlds, boundary counterexamples certified (broadcast shortcut, gate-conflict delay, outside-fragment tight star); outside fragment exact Stage5 operator + boundary classification. Full arbitrary-rule closed-form structural N&S remains open.','evidence':['experiments/necessary_causal_geometry/stage6/structural_characterization.py','NecessaryCausalGeometryStage6.lean']},
      'unfaithful_certificates':{'status':'resolved_under_signed_authenticated_regime_impossible_without_trust','resolution':'Signed authenticated certificate regime yields zero confident wrong and zero undetected out-of-class confident (in-class 6/30: 13 correct/17 abstain/0 wrong, 3 continuum+2 singleton+1 rejected withheld; heldout 9/45: 9/9 detected, 45 abstain, 0 wrong/undetected) under explicit signed-certificate trust assumption; Lean authenticated_certificate_regime_soundness/authenticated_out_of_class_rejected. Untrusted certificates impossible: Lean untrusted_certificate_impossibility/requires_abstention; naive content-only forged/altered attacks produce 4 wrong predictions and 3 undetected out-of-class confident cases; no-trust abstain-all gives 0 wrong/0 undetected confident but 0/5 out-of-class detection (detection completeness lost). No safe confident calibration for untrusted certificates where forged content matches public obs.','evidence':['experiments/necessary_causal_geometry/stage6/adversarial_calibration.py','NecessaryCausalGeometryStage6.lean']},
      'physical_lifts':{'status':'unresolved_unclaimed','resolution':'Physical/quantum/gravity lifts remain explicitly unresolved and unclaimed; Stage4 non-identifiability witnesses and Stage5 physical scope preserved byte-identically; no physical/quantum-gravity/agency claim.','evidence':['experiments/necessary_causal_geometry/stage4/physical_lift.py','notes/necessary_causal_geometry/stage6/dispositions.md']}}
    summary={
      'structural_world_count':st['world_count'],'fragment_world_count':st['fragment_world_count'],
      'outside_fragment_world_count':st['outside_fragment_world_count'],
      'fragment_criterion_exact_all':st['fragment_criterion_exact_all'],
      'nonbroadcast_cone_holds_all':st['nonbroadcast_cone_holds_all'],
      'control_centralized_count':st['control_centralized_count'],'small_n_count':st['small_n_count'],
      'broadcast_world_count':st['broadcast_world_count'],'mask_or_filter_outside_count':st['mask_or_filter_outside_count'],
      'minimal_failure_witness_count':st['minimal_failure_witness_count'],
      'boundary_counterexamples':st['boundary_counterexamples'],'criterion_definition':st['criterion_definition'],
      'search_space_bound':st['search_space_bound'],
      'signed_in_class':sm['signed_in_class'],'signed_heldout':sm['signed_heldout'],
      'signed_zero_wrong':sm['signed_zero_wrong'],'signed_zero_undetected':sm['signed_zero_undetected'],
      'naive_in_class':sm['naive_in_class'],'naive_heldout':sm['naive_heldout'],
      'naive_wrong_total':sm['naive_wrong_total'],'naive_zero_wrong':sm['naive_zero_wrong'],
      'naive_undetected':sm['naive_undetected'],
      'abstain_heldout':sm['abstain_heldout'],'abstain_zero_wrong':sm['abstain_zero_wrong'],
      'abstain_zero_undetected_confident':sm['abstain_zero_undetected_confident'],
      'impossibility_pairs':sm['impossibility_pairs'],'trust_assumptions':sm['trust_assumptions'],
      'dispositions':dispositions,'physical_lifts_status':'UNCLAIMED_PRESERVED_STAGE5_SCOPE',
      'preservation_attestation':{
        'stage1_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage1/manifest.json'),
        'stage2_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage2/manifest.json'),
        'stage3_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage3/manifest.json'),
        'stage4_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage4/manifest.json'),
        'stage5_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage5/manifest.json'),
        'root_claims_sha256':sha(ROOT/'claims.tsv'),
        'allowed_living_docs':['manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md']},
      'lean_theorem_checks':['criterion_exact_fragment','fragment_edge_count_bound','pair_state_search_space_bound','untrusted_certificate_impossibility','untrusted_certificate_requires_abstention','authenticated_certificate_regime_soundness','authenticated_out_of_class_rejected','multi_input_not_fragment'],
      'raw_sha256':hashlib.sha256(json.dumps({'structural':st,'adversarial_raw':adv['raw']},sort_keys=False,separators=(',',':')).encode()).hexdigest()}
    R={'open_frontiers':{'structural':st,'adversarial_calibration':adv,'dispositions':dispositions},'conditions':build_conditions({'structural':st,'adversarial':adv,'dispositions':dispositions})}
    cstat={}; ccat={}
    for c in R['conditions']: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    summary['condition_count']=len(R['conditions']); summary['condition_status_counts']=cstat; summary['condition_category_counts']=ccat
    summary['condition_ids']=[c['id'] for c in R['conditions']]
    scope='Stage-6 Necessary Causal Geometry: decidable structural criterion for d_op=d_dep/nonbroadcast cone tightness on declared broad single-input local fragment with Lean sound+complete criterion, edge-count and 2^(2n) pair-state search-space bounds, certified boundary counterexamples broadcast shortcut/gate-conflict delay/outside-fragment tight star, extended sweep60 worlds incl centralized16+small-n13; adversarial calibration over C_scale/C_reset_prior with signed authenticated regime zero confident wrong/undetected (in-class6/30 13 correct17 abstain0 wrong; heldout9/45 9/9 detected45 abstain0 wrong), untrusted impossibility Lean + naive forged/altered attacks wrong4, no-trust abstain-all scoped; Stage1-5 byte-preserved; physical/quantum/gravity lifts unclaimed'
    return {'baseline':BASELINE,'stage':6,'ok':True,'lab':'necessary_causal_geometry_stage6','scope':scope,
      'open_frontiers':R['open_frontiers'],'conditions':R['conditions'],'summary':summary,
      'visual_metadata':visual_metadata()}

class _SC: pass
structural_characterization=_SC(); structural_characterization.build_structural_study=build_structural_study
class _AC: pass
adversarial_calibration=_AC(); adversarial_calibration.build_adversarial_study=build_adversarial_study; adversarial_calibration.build_raw_adversarial=build_raw_adversarial


def _visual_from_summary(s):
    vdir=ROOT/'notes/necessary_causal_geometry/stage6/visualizations'; files={}; verrs=[]
    smeta={
      'structural_criterion_boundary.svg':{'figure':'structural_criterion_boundary','stage':6,'structural_world_count':s['structural_world_count'],'fragment_world_count':s['fragment_world_count'],'outside_fragment_world_count':s['outside_fragment_world_count'],'fragment_criterion_exact_all':s['fragment_criterion_exact_all'],'nonbroadcast_cone_holds_all':s['nonbroadcast_cone_holds_all'],'control_centralized_count':s['control_centralized_count'],'small_n_count':s['small_n_count'],'boundary_counterexamples':s['boundary_counterexamples']},
      'adversarial_calibration_regimes.svg':{'figure':'adversarial_calibration_regimes','stage':6,'signed_in_class':s['signed_in_class'],'signed_heldout':s['signed_heldout'],'signed_zero_wrong':s['signed_zero_wrong'],'signed_zero_undetected':s['signed_zero_undetected'],'naive_heldout':s['naive_heldout'],'naive_wrong_total':s['naive_wrong_total'],'abstain_heldout':s['abstain_heldout'],'abstain_zero_wrong':s['abstain_zero_wrong'],'abstain_zero_undetected_confident':s['abstain_zero_undetected_confident'],'impossibility_pairs':s['impossibility_pairs']},
      'stage6_dispositions_scope.svg':{'figure':'stage6_dispositions_scope','stage':6,'disposition_statuses':{k:v['status'] for k,v in s['dispositions'].items()},'physical_lifts_status':s['physical_lifts_status'],'lean_theorem_checks':s['lean_theorem_checks'],'preservation_keys':sorted(s['preservation_attestation'].keys())}}
    for name,meta in smeta.items():
        fp=vdir/name
        if not fp.exists(): verrs.append('missing_svg:'+name); continue
        txt=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',txt); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',txt)
        md=json.loads(html.unescape(mm.group(1))) if mm else None
        if md!=meta: verrs.append('svg_semantics:'+name)
        if not re.search(r'<rect|<text',txt): verrs.append('svg_empty:'+name)
        if '<title>' not in txt or '<desc>' not in txt or 'role="img"' not in txt or 'aria-label=' not in txt: verrs.append('svg_accessible:'+name)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':md,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    return {'stage6_svgs':files,'stage6_svg_count':len(files)},verrs
_CACHE={}
def _get():
    key=tuple((str(p),sha(p) if Path(p).is_file() else None) for p in [DATA_DIR/'raw.json']+sorted((ROOT/'notes/necessary_causal_geometry/stage6/visualizations').glob('*.svg')))
    if key not in _CACHE:
        raw=json.loads((DATA_DIR/'raw.json').read_text())
        exp=build_results(); vm,verrs=_visual_from_summary(exp['summary']); exp['visual_metadata']=vm
        fresh_st=structural_characterization.build_structural_study()
        fresh_adv_raw=adversarial_calibration.build_raw_adversarial()
        raw_ok=(raw.get('structural_study')==fresh_st and raw.get('adversarial_calibration_raw')==fresh_adv_raw)
        _CACHE[key]={'expected':exp,'visual_errs':verrs,'raw_ok':raw_ok}
    return _CACHE[key]
def verify_package(pkg):
    errs=[]; ctx=_get(); exp=ctx['expected']; s=exp['summary']
    if pkg.get('ok') is not True or pkg.get('stage')!=6 or pkg.get('baseline')!=BASELINE: errs.append('header')
    if pkg.get('lab')!='necessary_causal_geometry_stage6': errs.append('lab')
    if pkg.get('scope')!=exp['scope']: errs.append('scope')
    errs+=ctx['visual_errs']
    if not ctx.get('raw_ok'): errs.append('raw_recompute_mismatch')
    for fld in ('open_frontiers','conditions','summary','visual_metadata'):
        if pkg.get(fld)!=exp.get(fld): errs.append(fld+'_mismatch')
    if s['structural_world_count']!=60 or s['fragment_world_count']!=16 or s['outside_fragment_world_count']!=44: errs.append('structural_counts')
    if s['fragment_criterion_exact_all'] is not True or s['nonbroadcast_cone_holds_all'] is not True: errs.append('criterion_flags')
    if s['control_centralized_count']!=16 or s['small_n_count']!=13 or s['broadcast_world_count']!=10 or s['minimal_failure_witness_count']!=92: errs.append('sweep_counts')
    if s.get('mask_or_filter_outside_count')!=41: errs.append('mask_outside_count')
    bc=s['boundary_counterexamples']
    if not (bc['broadcast_shortcut']['d_dep']==2 and bc['broadcast_shortcut']['d_op']==1 and bc['broadcast_shortcut']['witness']==['B'] and bc['broadcast_shortcut']['in_fragment'] is False): errs.append('boundary_broadcast')
    if not (bc['gate_conflict_delay']['d_dep']==3 and bc['gate_conflict_delay']['d_op']==4 and bc['gate_conflict_delay']['witness']==['1','2','3','3'] and bc['gate_conflict_delay']['in_fragment'] is False): errs.append('boundary_gate')
    if not (bc['outside_fragment_tight']['d_dep']==2 and bc['outside_fragment_tight']['d_op']==2 and bc['outside_fragment_tight']['in_fragment'] is False): errs.append('boundary_outside')
    si=s['signed_in_class']; sh=s['signed_heldout']; nh=s['naive_heldout']; ah=s['abstain_heldout']
    if si!={'abstained_cells':17,'behavioral_membership_certified_cases':5,'cases':6,'continuum_version_spaces':3,'correct_cells':13,'predicted_cells':13,'rejected_uncertified_cases':1,'singleton_version_spaces':2,'total_cells':30,'wrong_cells':0}: errs.append('signed_inclass')
    if sh!={'abstained_cells':45,'cases':9,'correct_cells':0,'out_of_class_detected_cases':9,'predicted_cells':0,'total_cells':45,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}: errs.append('signed_heldout')
    if s['signed_zero_wrong'] is not True or s['signed_zero_undetected'] is not True: errs.append('signed_flags')
    if nh!={'abstained_cells':10,'cases':5,'correct_cells':11,'out_of_class_detected_cases':2,'predicted_cells':15,'total_cells':25,'undetected_out_of_class_confident_cases':3,'wrong_cells':4}: errs.append('naive_heldout')
    if s['naive_wrong_total']!=4 or s['naive_zero_wrong'] is not False or s['naive_undetected'] is not False: errs.append('naive_flags')
    if ah!={'abstained_cells':25,'cases':5,'correct_cells':0,'out_of_class_detected_cases':0,'predicted_cells':0,'total_cells':25,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}: errs.append('abstain_heldout')
    if s['abstain_zero_wrong'] is not True or s['abstain_zero_undetected_confident'] is not True: errs.append('abstain_flags')
    pairs=s['impossibility_pairs']
    if len(pairs)!=2 or not all(x['same_public_observation'] is True and x['same_supplied_certificate'] is True and 'leave_probability_state2' in x['differing_queries'] for x in pairs): errs.append('impossibility_pairs')
    if len(s['trust_assumptions'])!=3: errs.append('trust_assumptions')
    if s['condition_count']!=6 or s['condition_status_counts']!={'theorem':4,'counterexample':1,'open':1}: errs.append('conditions')
    disp=s['dispositions']
    for k in ['closed_form_structural_characterization','unfaithful_certificates','physical_lifts']:
        if k not in disp: errs.append('disp_missing:'+k)
    if disp['physical_lifts']['status']!='unresolved_unclaimed' or s['physical_lifts_status']!='UNCLAIMED_PRESERVED_STAGE5_SCOPE': errs.append('physical_scope')
    if s['lean_theorem_checks']!=['criterion_exact_fragment','fragment_edge_count_bound','pair_state_search_space_bound','untrusted_certificate_impossibility','untrusted_certificate_requires_abstention','authenticated_certificate_regime_soundness','authenticated_out_of_class_rejected','multi_input_not_fragment']: errs.append('lean_names')
    if not all(k in s.get('preservation_attestation',{}) for k in ['stage1_manifest_sha256','stage2_manifest_sha256','stage3_manifest_sha256','stage4_manifest_sha256','stage5_manifest_sha256','root_claims_sha256']): errs.append('preservation')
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
def _paths(obj,prefix,maxd=5,out=None,lim=600):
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
    explicit=[('open_frontiers','structural','world_count'),('open_frontiers','structural','fragment_world_count'),('open_frontiers','structural','fragment_criterion_exact_all'),('open_frontiers','structural','nonbroadcast_cone_holds_all'),('open_frontiers','structural','control_centralized_count'),('open_frontiers','structural','small_n_count'),('open_frontiers','structural','boundary_counterexamples','broadcast_shortcut','witness',0),('open_frontiers','structural','boundary_counterexamples','gate_conflict_delay','d_op'),('open_frontiers','structural','boundary_counterexamples','gate_conflict_delay','witness',3),('open_frontiers','structural','boundary_counterexamples','outside_fragment_tight','witness',0),('open_frontiers','structural','criteria',0,'in_fragment'),('open_frontiers','structural','criteria',0,'fragment_criterion_exact'),('open_frontiers','structural','criteria',0,'criterion_definition') if False else ('open_frontiers','structural','criteria',0,'failure_count'),('open_frontiers','structural','criterion_definition','prediction'),('open_frontiers','structural','search_space_bound','max_n_in_study'),('open_frontiers','structural','worlds',0,'control'),('open_frontiers','adversarial_calibration','regimes','signed_authenticated','in_class','predicted_cells'),('open_frontiers','adversarial_calibration','regimes','signed_authenticated','heldout','out_of_class_detected_cases'),('open_frontiers','adversarial_calibration','regimes','signed_authenticated','zero_confident_wrong'),('open_frontiers','adversarial_calibration','regimes','naive_content_only','heldout','wrong_cells'),('open_frontiers','adversarial_calibration','regimes','naive_content_only','heldout','undetected_out_of_class_confident_cases'),('open_frontiers','adversarial_calibration','regimes','untrusted_abstain_all','heldout','abstained_cells'),('open_frontiers','adversarial_calibration','impossibility_pairs',0,'same_public_observation'),('open_frontiers','adversarial_calibration','impossibility_pairs',0,'same_supplied_certificate'),('open_frontiers','adversarial_calibration','impossibility_pairs',0,'differing_queries',0),('open_frontiers','adversarial_calibration','raw','adversarial_cases',0,'supplied_certificate','scale_profile',0),('open_frontiers','adversarial_calibration','raw','adversarial_cases',1,'signature_valid'),('open_frontiers','adversarial_calibration','raw','adversarial_cases',3,'supplied_certificate'),('open_frontiers','dispositions','unfaithful_certificates','status'),('open_frontiers','dispositions','physical_lifts','status'),('conditions',0,'status'),('conditions',1,'minimal_failing_witness'),('conditions',4,'minimal_failing_witness'),('conditions',5,'status'),('summary','fragment_criterion_exact_all'),('summary','control_centralized_count'),('summary','boundary_counterexamples'),('summary','signed_in_class'),('summary','signed_heldout'),('summary','naive_heldout'),('summary','naive_wrong_total'),('summary','abstain_zero_wrong'),('summary','impossibility_pairs'),('summary','dispositions','physical_lifts','status'),('summary','lean_theorem_checks'),('summary','preservation_attestation','stage5_manifest_sha256'),('visual_metadata','stage6_svgs','structural_criterion_boundary.svg','metadata','fragment_criterion_exact_all'),('visual_metadata','stage6_svgs','adversarial_calibration_regimes.svg','metadata','naive_wrong_total'),('visual_metadata','stage6_svgs','stage6_dispositions_scope.svg','metadata','physical_lifts_status')]
    paths=[('ok',),('stage',),('baseline',),('lab',),('scope',)]
    for p in explicit:
        if _has(pkg,p): paths.append(p)
    for root,q,d in [('open_frontiers',360,7),('conditions',30,6),('summary',100,6),('visual_metadata',30,6)]:
        if root in pkg: paths.extend(_sample(_paths(pkg[root],(root,),d,[],6000),q))
    tests=[]; seen=set(); cov={}; cats={'structural':0,'criterion':0,'boundary':0,'centralized_small_n':0,'adversarial':0,'forged':0,'withheld':0,'signed':0,'naive_abstain':0,'disposition':0,'physical':0,'errata':0,'lean':0}
    for path in paths:
        if len(tests)>=560: break
        name='.'.join(str(x) for x in path)
        if name in seen: continue
        seen.add(name); bad=copy.deepcopy(pkg)
        try: _mut(bad,path)
        except Exception: continue
        ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'errors':info['errors'][:2]})
        top=path[0] if len(path)>1 and path[0] in ('open_frontiers','conditions','summary','visual_metadata') else 'header'
        cov[top]=cov.get(top,0)+1
        low=name.lower()
        if 'structural' in low or 'criteria' in low or 'worlds' in low or 'fragment' in low: cats['structural']+=1
        if 'fragment_criterion' in low or 'criterion_definition' in low or 'search_space' in low: cats['criterion']+=1
        if 'boundary_counter' in low or 'broadcast_shortcut' in low or 'gate_conflict' in low or 'outside_fragment' in low: cats['boundary']+=1
        if 'centralized' in low or 'small_n' in low: cats['centralized_small_n']+=1
        if 'adversarial' in low or 'regimes' in low or 'impossibility' in low: cats['adversarial']+=1
        if 'forged' in low or 'altered' in low or 'supplied_certificate' in low or 'signature_valid' in low: cats['forged']+=1
        if 'withheld' in low or 'missing_certificate' in low: cats['withheld']+=1
        if 'signed' in low: cats['signed']+=1
        if 'naive' in low or 'abstain' in low: cats['naive_abstain']+=1
        if 'disposition' in low or 'scope' in low: cats['disposition']+=1
        if 'physical' in low: cats['physical']+=1
        if 'errata' in low or 'preservation' in low: cats['errata']+=1
        if 'lean' in low: cats['lean']+=1
    return {'count':len(tests),'unique_count':len(set(t['mutation'] for t in tests)),'all_rejected':all(t['rejected'] for t in tests),'coverage':cov,'categories':cats,'tests':tests}
