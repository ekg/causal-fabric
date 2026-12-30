"""Exact finite causal-geometry laboratory and blinded three-team evaluation."""
from __future__ import annotations
from collections import deque
from itertools import permutations
from pathlib import Path
import json
from . import catalog, generator, evaluator

def eval_rule(rule,state):
    idx=0
    for p,j in enumerate(rule['inputs']): idx |= ((state>>j)&1)<<p
    return rule['table'][idx]

def apply_event(world,ev,state):
    k=ev['kind']; n=world['n']
    if k=='local':
        i=ev['site']; b=eval_rule(world['rules'][i],state)
        return (state & ~(1<<i)) | (b<<i)
    if k=='broadcast_copy':
        b=(state>>ev['source'])&1
        return ((1<<n)-1) if b else 0
    raise ValueError(k)

def query_value(world,q):
    init,u,b,word,v=q
    x=(init & ~(1<<u)) | ((1 if b else 0)<<u)
    evmap={e['name']:e for e in world['events']}
    for name in word: x=apply_event(world,evmap[name],x)
    return (x>>v)&1

def essential_dependencies(rule):
    ins=rule['inputs']; tab=rule['table']; k=len(ins); deps=set()
    for p,j in enumerate(ins):
        found=False
        for m in range(1<<k):
            if not (m>>p)&1 and tab[m]!=tab[m|(1<<p)]:
                found=True; break
        if found: deps.add(j)
    return deps

def _perm_state(state,pi):
    out=0; n=len(pi)
    for i in range(n):
        if (state>>i)&1: out |= 1<<pi[i]
    return out

def analyze_world(w):
    n=w['n']; N=1<<n; evs=w['events']; E=len(evs)
    tr=[[apply_event(w,ev,s) for s in range(N)] for ev in evs]
    # supplied graph shortest paths
    INF=None
    sd=[[INF]*n for _ in range(n)]
    for i in range(n): sd[i][i]=0
    for a,b in w['supplied_edges']:
        if sd[a][b] is None or 1<sd[a][b]: sd[a][b]=1
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if sd[i][k] is not None and sd[k][j] is not None:
                    v=sd[i][k]+sd[k][j]
                    if sd[i][j] is None or v<sd[i][j]: sd[i][j]=v
    # actual essential dependency graph
    dep_edges=set()
    for i,r in enumerate(w['rules']):
        for j in essential_dependencies(r):
            if j!=i: dep_edges.add((j,i))
    dd=[[INF]*n for _ in range(n)]
    for i in range(n):
        dd[i][i]=0; q=deque([i])
        while q:
            u=q.popleft()
            for v in range(n):
                if (u,v) in dep_edges and dd[i][v] is None:
                    dd[i][v]=dd[i][u]+1; q.append(v)
    # exact operational intervention-response distance
    op=[[None]*n for _ in range(n)]; opword=[[None]*n for _ in range(n)]
    for u in range(n):
        init_pairs=[]
        for x in range(N):
            if ((x>>u)&1)==0: init_pairs.append((x,x|(1<<u)))
        for v in range(n):
            if u==v:
                op[u][v]=0; opword[u][v]=[]; continue
            seen=set(init_pairs); q=deque((a,b,0,[]) for a,b in init_pairs)
            found=None
            while q:
                a,b,d,wd=q.popleft()
                if ((a>>v)&1)!=((b>>v)&1):
                    found=(d,wd); break
                for ei in range(E):
                    na,nb=tr[ei][a],tr[ei][b]
                    if (na,nb) not in seen:
                        seen.add((na,nb)); q.append((na,nb,d+1,wd+[evs[ei]['name']]))
            if found:
                op[u][v]=found[0]; opword[u][v]=found[1]
    # persistence, generativity, repairability
    V=set(w['viable_states']); init=w['initial']
    def reach(st):
        seen={st}; q=deque([st])
        while q:
            x=q.popleft()
            for ei in range(E):
                y=tr[ei][x]
                if y not in seen: seen.add(y); q.append(y)
        return seen
    reach0=reach(init)
    persistent=all(x in V for x in reach0)
    generative=any(x in V and x!=init for x in reach0)
    repairable=True; damaged_reach=[]
    for i in range(n):
        dmg=init^(1<<i); rr=reach(dmg)
        if not any(y in V for y in rr): repairable=False
        damaged_reach.append(len(rr))
    # role equivalence via transition-system/supplied/viable automorphisms
    autos=[]
    for pi in permutations(range(n)):
        ok=True
        # local events commute with permuted sites; broadcast events must preserve source and commute
        for ev_i,ev in enumerate(evs):
            if ev['kind']=='local':
                site=ev['site']; target_i=None
                for ej,e2 in enumerate(evs):
                    if e2['kind']=='local' and e2['site']==pi[site]: target_i=ej; break
                if target_i is None: ok=False; break
                for x in range(N):
                    if _perm_state(tr[ev_i][x],pi)!=tr[target_i][_perm_state(x,pi)]: ok=False; break
            elif ev['kind']=='broadcast_copy':
                if pi[ev['source']]!=ev['source']: ok=False; break
                for x in range(N):
                    if _perm_state(tr[ev_i][x],pi)!=tr[ev_i][_perm_state(x,pi)]: ok=False; break
            if not ok: break
        if ok:
            if {(pi[a],pi[b]) for a,b in w['supplied_edges']}!=set(map(tuple,w['supplied_edges'])): ok=False
        if ok:
            if {_perm_state(x,pi) for x in V}!=V: ok=False
        if ok: autos.append(pi)
    seen=set(); role_classes=[]
    for i in range(n):
        if i in seen: continue
        orb=sorted({pi[i] for pi in autos})
        seen|=set(orb); role_classes.append(orb)
    role_classes.sort(key=lambda c:c[0])
    mismatch=[]
    for u in range(n):
        for v in range(n):
            if sd[u][v]!=dd[u][v] or sd[u][v]!=op[u][v]:
                mismatch.append({'u':u,'v':v,'supplied':sd[u][v],'dependency':dd[u][v],'operational':op[u][v]})
    dead=[x for x in mismatch if x['supplied'] is not None and (x['operational'] is None or x['operational']>x['supplied'])]
    hist={}
    for u in range(n):
        for v in range(n):
            key='inf' if op[u][v] is None else str(op[u][v]); hist[key]=hist.get(key,0)+1
    finite_vals=[op[u][v] for u in range(n) for v in range(n) if op[u][v] is not None]
    all_access=all(op[u][v] is not None for u in range(n) for v in range(n))
    supplied_pairs=[[u,v] for u in range(n) for v in range(n) if u!=v and sd[u][v] is not None]
    dep_pairs=[[u,v] for u in range(n) for v in range(n) if u!=v and dd[u][v] is not None]
    op_pairs=[[u,v] for u in range(n) for v in range(n) if u!=v and op[u][v] is not None]
    mutual=[[u,v] for u in range(n) for v in range(u+1,n) if op[u][v] is not None and op[v][u] is not None]
    # connected components of mutual accessibility graph
    adj={i:set() for i in range(n)}
    for u,v in mutual: adj[u].add(v); adj[v].add(u)
    seen_c=set(); comps=[]
    for start in range(n):
        if start in seen_c: continue
        stack=[start]; comp=set()
        while stack:
            x=stack.pop()
            if x in comp: continue
            comp.add(x)
            for y in adj[x]:
                if y not in comp: stack.append(y)
        seen_c|=comp; comps.append(sorted(comp))
    comps.sort(key=lambda c:c[0])
    # canonical operational geometry invariant under site relabeling
    best=None
    for pi in permutations(range(n)):
        # pi maps new index -> old index
        flat=[]
        for a in range(n):
            for b in range(n):
                val=op[pi[a]][pi[b]]
                flat.append(-1 if val is None else val)
        tup=tuple(flat)
        if best is None or tup<best: best=tup
    intrinsic_sig=list(best)
    return {'id':w['id'],'family':w['family'],'n':n,'description':w['description'],
      'supplied_accessibility_pairs':supplied_pairs,'dependency_accessibility_pairs':dep_pairs,
      'operational_accessibility_pairs':op_pairs,'emergent_operational_pairs':mismatch,
      'mutual_accessibility_edges':mutual,'shared_causal_fabric_components':comps,
      'shared_causal_fabric':{'mutual_edges':mutual,'components':comps,
        'all_pairs_mutual':len(mutual)==n*(n-1)//2,
        'definition':'undirected relation u~v iff finite operational intervention accessibility holds in both directions'},
      'intrinsic_geometry_signature':intrinsic_sig,
      'intrinsic_geometry_definition':'canonical minimum over all site permutations of the operational distance matrix (None encoded -1); representation-invariant relational signature',
      'supplied_dist':sd,'dependency_dist':dd,'operational_dist':op,'operational_witnesses':opword,
      'dependency_edges':[list(e) for e in sorted(dep_edges)],
      'path_mismatches':mismatch,'dead_edge_pairs':dead,'mismatch_count':len(mismatch),
      'reachable_count':len(reach0),'persistent':persistent,'generative':generative,'repairable':repairable,
      'damaged_reachable_sizes':damaged_reach,'role_classes':role_classes,
      'role_class_count':len(role_classes),'role_class_sizes':sorted([len(c) for c in role_classes]),
      'operational_diameter':max(finite_vals) if finite_vals else None,
      'all_pairs_operationally_accessible':all_access,
      'operational_distance_histogram':hist,
      'supplied_vs_operational_exact_match':sd==op,
      'supplied_vs_dependency_exact_match':sd==dd}

def compute_indistinguishable_pairs(raw,ana,lab_eval):
    wm={w['id']:w for w in raw['worlds']}
    def sig(wid,queries): return [query_value(wm[wid],q) for q in queries]
    pair1=['h06_dead_shortcut_c4','h07_no_shortcut_c4']
    s1p=sig(pair1[0],raw['allowed_queries']); s1h=sig(pair1[0],raw['heldout_queries'])
    s2p=sig(pair1[1],raw['allowed_queries']); s2h=sig(pair1[1],raw['heldout_queries'])
    cert1={'pair':pair1,'public_signature_equal':s1p==s2p,'heldout_signature_equal':s1h==s2h,
      'all_behavioral_queries_equal':s1p==s2p and s1h==s2h,
      'world_class':[raw['world_class'][x] for x in pair1],
      'supplied_edges_equal':sorted(map(tuple,wm[pair1[0]]['supplied_edges']))==sorted(map(tuple,wm[pair1[1]]['supplied_edges'])),
      'supplied_edges_A':wm[pair1[0]]['supplied_edges'],'supplied_edges_B':wm[pair1[1]]['supplied_edges'],
      'operational_distances_equal':ana[pair1[0]]['operational_dist']==ana[pair1[1]]['operational_dist'],
      'role_classes_A':ana[pair1[0]]['role_classes'],'role_classes_B':ana[pair1[1]]['role_classes'],
      'roles_differ':ana[pair1[0]]['role_classes']!=ana[pair1[1]]['role_classes'],
      'class_identifiable_from_public_behavior':False,
      'reason':'identical local transition rules and all query behaviors; supplied dead edge changes supplied geometry/roles but is unobservable from behavior'}
    group=['h03_ring_majority_c4','h05_star_oneway_c4','h10_centralized_const_c4']
    gs={gid:sig(gid,raw['allowed_queries']) for gid in group}
    same_public=all(gs[group[0]]==gs[g] for g in group)
    diffs=[]
    for idx,q in enumerate(raw['heldout_queries']):
        vals={gid:sig(gid,raw['heldout_queries'])[idx] for gid in group}
        if len(set(vals.values()))>1: diffs.append({'query_index':idx,'query':q,'values':vals})
    cert2={'group':group,'public_signature_equal':same_public,'heldout_differing_cells':len(diffs),
      'first_separating_certificate':diffs[0] if diffs else None,
      'world_class':{g:raw['world_class'][g] for g in group},
      'observer_case_abstention':{cid:lab_eval['cases'][cid]['outcome'] for cid in lab_eval['cases'] if lab_eval['cases'][cid]['world_id'] in group}}
    return {'exact_indistinguishable_pair':cert1,'compatible_set_separating_group':cert2}

def low_diameter_mimicry(ana):
    a=ana['c01_ring_xor_c5']; b=ana['c02_star_or_c5']
    features=['persistent','generative','repairable','all_pairs_operationally_accessible','operational_diameter']
    matched=[k for k in features if a[k]==b[k]]
    differing=[k for k in features+['role_class_count','role_class_sizes','operational_distance_histogram'] if a.get(k)!=b.get(k)]
    return {'ring_world':'c01_ring_xor_c5','low_diameter_world':'c02_star_or_c5',
      'matched_features':matched,'differing_features':differing,
      'ring_values':{k:a[k] for k in features+['role_class_count','role_class_sizes','operational_distance_histogram']},
      'star_values':{k:b[k] for k in features+['role_class_count','role_class_sizes','operational_distance_histogram']},
      'mimics_declared_subset':matched==features and 'role_class_count' in differing,
      'note':'low-diameter star matches operational diameter/accessibility and persistence/generativity/repairability features, but fails homogeneous role geometry and distance histogram'}

def supplied_metric_baseline(raw,ana):
    w='h06_dead_shortcut_c4'
    return {'world':w,'pair':[0,3],
      'supplied_graph_distance':ana[w]['supplied_dist'][0][3],
      'operational_distance':ana[w]['operational_dist'][0][3],
      'operational_witness':ana[w]['operational_witnesses'][0][3],
      'supplied_metric_prediction_wrong':ana[w]['supplied_dist'][0][3]!=ana[w]['operational_dist'][0][3],
      'reason':'supplied edge 0->3 is ignored by local rule 3; true operational causal accessibility needs 3 local events'}

def build_stage1_lab(raw,lane_dir):
    lane=Path(lane_dir)
    ana={w['id']:analyze_world(w) for w in raw['worlds']}
    pub=lane/'data/lab/public'; priv=lane/'data/lab/private'
    generator.generate(raw,pub,priv)
    ev=evaluator.run_blinded(pub,priv,lane/'observer.py',lane/'data/lab/sandbox',lane/'data/lab/predictions.json')
    # In blinded evaluator all hidden truth outputs are held-out cells; compute pair certificates.
    pairs=compute_indistinguishable_pairs(raw,ana,ev)
    low=low_diameter_mimicry(ana)
    base=supplied_metric_baseline(raw,ana)
    controls={cid:ana[cid] for cid in raw['controls']}
    # geometry distinction evidence
    wm={w['id']:w for w in raw['worlds']}
    hyp=raw['hypothesis_ids']; classes=raw['world_class']
    def opgeom(wid):
        a=ana[wid]
        return {'operational_dist':a['operational_dist'],'persistent':a['persistent'],'generative':a['generative'],'repairable':a['repairable']}
    case_geom={}
    for cid,rec in ev['cases'].items():
        compat=rec['version_space']
        if not compat:
            nec={'vacuously_open':True,'compatible_models':0}
        else:
            nec={'compatible_models':len(compat),
              'necessary_persistent':len({ana[w]['persistent'] for w in compat})==1,
              'necessary_generative':len({ana[w]['generative'] for w in compat})==1,
              'necessary_repairable':len({ana[w]['repairable'] for w in compat})==1,
              'necessary_role_class_count':len({ana[w]['role_class_count'] for w in compat})==1,
              'necessary_shared_fabric_all_mutual':len({ana[w]['shared_causal_fabric']['all_pairs_mutual'] for w in compat})==1,
              'common_operational_distance_pairs':sum(1 for u in range(4) for v in range(4) if len({json.dumps(ana[w]['operational_dist'][u][v]) for w in compat})==1),
              'recoverable_operational_geometry':rec.get('geometry_prediction') is not None,
              'geometry_prediction':rec.get('geometry_prediction'),
              'geometry_truth':ev['truth']['cases'][cid].get('geometry_signature'),
              'geometry_recovered':rec.get('geometry_recovered')}
        case_geom[cid]={'necessary_geometry':nec}
    geom_dist={
      'supplied_geometry':'declared supplied_edges shortest-path matrix (h06 supplied d(0,3)=1)',
      'recoverable_geometry':'features identifiable from public intervention queries; observed via version-space geometry_prediction/geometry_recovered; unique geometry cases=%d, ambiguous=%d, abstain=%d'%(ev['metrics'].get('unique_geometry_recovery_cases',0),ev['metrics'].get('geometry_compatible_ambiguity_cases',0),ev['metrics'].get('geometry_abstention_cases',0)),
      'intrinsic_geometry':'canonical operational distance matrix modulo site relabeling (intrinsic_geometry_signature); h06 and h07 equal operational geometry though roles/supplied differ',
      'necessary_geometry':'features common to all compatible worlds in version space; exact per-case necessary flags computed in case_geometry',
      'emergent_geometry':'operational accessibility not present in supplied presentation: h06 pair [0,3] supplied1 operational3 witness [1,2,3]',
      'shared_causal_fabric':'mutual operational accessibility graph and connected components; defined in world_analysis.shared_causal_fabric',
      'observer_equivalence':'two worlds equivalent on query set Q iff all intervention-response outputs on Q agree; exact version space in blinded lab',
      'case_geometry':case_geom}
    return {'world_analysis':ana,'lab_evaluation':ev,'indistinguishable_certificates':pairs,
      'low_diameter_mimicry':low,'supplied_metric_baseline':base,'controls':controls,
      'geometry_distinctions':geom_dist,
      'definitions':{
        'world':'finite n-site Boolean state space; events are declared local rule updates or explicit specialized broadcast controls; no primitive global clock or supplied geometry assumed',
        'operational_accessibility':'d_op(u,v)=minimum length of an event word making an observer intervention at u observable at read port v over all base states; BFS on equal-event pair-state product',
        'dependency_lower_bound':'essential Boolean dependency graph edge j->i when rule i depends on bit j; any operational propagation word length is at least dependency path length',
        'supplied_geometry':'supplied_edges shortest-path metric d_supplied; compared against operational d_op and dependency metric',
        'recoverable_geometry':'geometry/features identifiable from public intervention responses; exact blinded version-space geometry predictions and recovery flags',
        'intrinsic_geometry':'canonical operational distance matrix under all site permutations (representation invariant)',
        'necessary_geometry':'features true in every admissible world compatible with the observations; computed per case across version space',
        'emergent_geometry':'operational accessibility not given by supplied presentation; h06 supplied vs operational mismatch is witness',
        'shared_causal_fabric':'mutual operational accessibility graph (edge iff accessible both ways) and its connected components',
        'persistent':'all states reachable from initial under local events remain in declared viable set V',
        'generative':'some reachable viable state is distinct from initial state',
        'repairable':'every single-site damage state can reach some viable state',
        'roles':'site orbits under automorphisms preserving transition rules, supplied edges, viable set (role-equivalence/representation invariance)',
        'observer_equivalence':'two worlds equivalent for an observer query set Q iff all intervention-response outputs on Q agree'},
      'unseen_ids':list(raw.get('unseen_ids',[])),'in_class_case_count':raw.get('in_class_case_count',9),'unseen_case_count':raw.get('unseen_case_count',0)}
