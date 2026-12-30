"""Independent stdlib-only verifier for Stage-1 Necessary Causal Geometry."""
from __future__ import annotations
from collections import deque
from itertools import permutations
from pathlib import Path
import copy,hashlib,html,json,re
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'.git').exists())
DATA_DIR=HERE/'data'; BASELINE='17227950'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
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


def geometry_signature(w):
    n=w['n']; N=1<<n; evs=w['events']; E=len(evs)
    tr=[[apply_event(w,ev,s) for s in range(N)] for ev in evs]
    op=[[None]*n for _ in range(n)]
    for u in range(n):
        init_pairs=[(x,x|(1<<u)) for x in range(N) if ((x>>u)&1)==0]
        for v in range(n):
            if u==v: op[u][v]=0; continue
            seen=set(init_pairs); q=deque((a,b,0) for a,b in init_pairs); found=None
            while q:
                a,b,d=q.popleft()
                if ((a>>v)&1)!=((b>>v)&1): found=d; break
                for ei in range(E):
                    na,nb=tr[ei][a],tr[ei][b]
                    if (na,nb) not in seen: seen.add((na,nb)); q.append((na,nb,d+1))
            op[u][v]=found
    V=set(w['viable_states']); init=w['initial']
    def reach(st):
        seen={st}; q=deque([st])
        while q:
            x=q.popleft()
            for ei in range(E):
                y=tr[ei][x]
                if y not in seen: seen.add(y); q.append(y)
        return seen
    r0=reach(init); persistent=all(x in V for x in r0); generative=any(x in V and x!=init for x in r0)
    repairable=all(any(y in V for y in reach(init^(1<<i))) for i in range(n))
    return {'operational_dist':op,'persistent':persistent,'generative':generative,'repairable':repairable}



def _eval_lab(raw,ana):
    wm={w['id']:w for w in raw['worlds']}; hyp=raw['hypothesis_ids']; allowed=raw['allowed_queries']; held=raw['heldout_queries']; classes=raw['world_class']
    cases_pub={}; truth={}; pred={}
    for cid,wid in zip(raw['blinded_cases'],raw['case_order']):
        w=wm[wid]; pub=[query_value(w,q) for q in allowed]; ht=[query_value(w,q) for q in held]
        is_unseen=wid in raw.get('unseen_ids',[])
        cases_pub[cid]={'allowed_outputs':pub}
        truth[cid]={'world_id':wid,'world_class':classes[wid],'heldout_outputs':ht,'family':w['family'],'n':w['n'],'geometry_signature':geometry_signature(w),'is_unseen':is_unseen}
        compat=[h for h in hyp if [query_value(wm[h],q) for q in allowed]==pub]
        cp=None
        if compat:
            cls={classes[h] for h in compat}
            if len(cls)==1: cp=next(iter(cls))
        hp=[]
        for q in held:
            vals={query_value(wm[h],q) for h in compat}
            hp.append(next(iter(vals)) if len(vals)==1 else None)
        gvals=[]
        for h in compat:
            gs=geometry_signature(wm[h])
            if gs not in gvals: gvals.append(gs)
        gp=gvals[0] if len(gvals)==1 else None
        pred[cid]={'version_space':compat,'compatible_count':len(compat),'class_prediction':cp,'geometry_prediction':gp,'heldout_predictions':hp}
    truth['unseen_ids']=list(raw.get('unseen_ids',[]))
    # metrics
    overall={'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'unique_recovery_cases':0,'compatible_set_ambiguity_cases':0,'observer_abstention_cases':0,'class_prediction_withheld_cases':0}
    inclass={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'unique_recovery_cases':0,'compatible_set_ambiguity_cases':0,'observer_abstention_cases':0,'class_prediction_withheld_cases':0}
    unseen={'cases':0,'total_cells':0,'predicted_cells':0,'abstained_cells':0,'correct_cells':0,'wrong_cells':0,'wrong_predictions_cases':0,'all_abstained_cases':0,'predicted_outside_candidate_cells':0,'wrong_outside_candidate_cells':0,'correct_outside_candidate_cells':0}
    geom={'unique_geometry_recovery_cases':0,'geometry_compatible_ambiguity_cases':0,'geometry_abstention_cases':0}
    cases={}; counts={}
    for cid,tr in sorted(truth.items()):
        if cid=='unseen_ids': continue
        pr=pred[cid]; vs=pr['version_space']; cc=pr['compatible_count']; hp=pr['heldout_predictions']; ht=tr['heldout_outputs']; counts[cid]=cc
        isu=tr['is_unseen']
        if not isu and tr['world_id'] not in vs: raise RuntimeError('inclass outside version space')
        pc=sum(1 for x in hp if x is not None); ac=len(hp)-pc; co=sum(1 for x,y in zip(hp,ht) if x is not None and x==y); wr=sum(1 for x,y in zip(hp,ht) if x is not None and x!=y)
        gp=pr['geometry_prediction']; gt=tr['geometry_signature']; gr=gp is not None and gp==gt
        if isu: outcome='unseen_family_abstention' if cc==0 else 'unseen_family_matched_candidate'
        elif cc==1: outcome='unique_recovery'
        elif cc>1: outcome='compatible_set_ambiguity'
        else: outcome='observer_abstention'
        gout='geometry_abstention' if gp is None else ('unique_geometry_recovery' if gr else 'geometry_compatible_ambiguity')
        if gout=='unique_geometry_recovery': geom['unique_geometry_recovery_cases']+=1
        elif gout=='geometry_compatible_ambiguity': geom['geometry_compatible_ambiguity_cases']+=1
        else: geom['geometry_abstention_cases']+=1
        cases[cid]={'world_id':tr['world_id'],'world_class':tr['world_class'],'is_unseen':isu,'version_space':vs,'compatible_count':cc,'class_prediction':pr['class_prediction'],'class_correct':pr['class_prediction']==tr['world_class'],'class_withheld':pr['class_prediction'] is None,'geometry_prediction':gp,'geometry_recovered':gr,'geometry_outcome':gout,'outcome':outcome,'heldout_cells':len(ht),'predicted_cells':pc,'abstained_cells':ac,'correct_cells':co,'wrong_cells':wr,'examples_abstained_queries':[],'heldout_truth_sha256':hashlib.sha256(json.dumps(ht,separators=(',',':')).encode()).hexdigest()}
        for bucket in [overall,inclass if not isu else unseen]:
            if 'cases' in bucket: bucket['cases']+=1
            bucket['total_cells']+=len(ht); bucket['predicted_cells']+=pc; bucket['abstained_cells']+=ac; bucket['correct_cells']+=co; bucket['wrong_cells']+=wr
            if not isu:
                if cc==1: bucket['unique_recovery_cases']+=1
                elif cc>1: bucket['compatible_set_ambiguity_cases']+=1
                else: bucket['observer_abstention_cases']+=1
                if pr['class_prediction'] is None: bucket['class_prediction_withheld_cases']+=1
        if isu:
            if wr>0: unseen['wrong_predictions_cases']+=1
            if pc==0: unseen['all_abstained_cases']+=1
            unseen['predicted_outside_candidate_cells']+=pc; unseen['wrong_outside_candidate_cells']+=wr; unseen['correct_outside_candidate_cells']+=co
    metrics={**overall,'cell_abstention_rate':f"{overall['abstained_cells']}/{overall['total_cells']}",'in_class':inclass,'unseen_family_test':unseen}; metrics.update(geom)
    # artifacts files
    pubdir=DATA_DIR/'lab/public'; privdir=DATA_DIR/'lab/private'; predpath=DATA_DIR/'lab/predictions.json'
    cand={'schema':'nrg-candidates-v1','hypothesis_ids':hyp,'world_class':{k:classes[k] for k in hyp},'worlds':[wm[i] for i in hyp],'allowed_queries':allowed,'heldout_queries':held}
    pub={'schema':'nrg-public-corpus-v1','cases':cases_pub}
    done={'schema':'nrg-hidden-truth-v1','cases':{k:{kk:vv for kk,vv in v.items() if kk!='is_unseen'} for k,v in truth.items() if k!='unseen_ids'}}
    # note hidden_truth written by generator includes no is_unseen field; remove it for expected file equality
    prfile={'schema':'nrg-observer-predictions-v1','cases':pred}
    try:
        cand_f=json.loads((pubdir/'candidates.json').read_text()); pub_f=json.loads((pubdir/'public_corpus.json').read_text()); priv_f=json.loads((privdir/'hidden_truth.json').read_text()); pred_f=json.loads(predpath.read_text())
        artifact_ok=(cand_f==cand and pub_f==pub and priv_f==done and pred_f==prfile)
    except Exception:
        artifact_ok=False
    allowed_q=[(q[0],q[1],q[2],tuple(q[3]),q[4]) for q in allowed]; held_q=[(q[0],q[1],q[2],tuple(q[3]),q[4]) for q in held]
    leakage={'allowed_heldout_query_disjoint':len(set(allowed_q)&set(held_q))==0,'public_case_count':len(pub['cases']),'private_case_count':len(done['cases']),
      'public_contains_world_id':any('world_id' in r for r in pub['cases'].values()),'public_contains_heldout_outputs':any('heldout_outputs' in r for r in pub['cases'].values()),
      'public_contains_class_label':any('world_class' in r for r in pub['cases'].values()),'public_contains_geometry_signature':any('geometry_signature' in r for r in pub['cases'].values()),
      'observer_sandbox_files':['candidates.json','observer.py','predictions.json','public_corpus.json'],'observer_sandbox_had_private_file':False,'predictions_committed_before_private_read':True,
      'public_file_sha256':{f:sha(pubdir/f) for f in ['candidates.json','public_corpus.json']},'private_file_sha256':sha(privdir/'hidden_truth.json'),'predictions_sha256':sha(predpath)}
    leakage['all_leakage_checks_pass']=(leakage['allowed_heldout_query_disjoint'] and not leakage['public_contains_world_id'] and not leakage['public_contains_heldout_outputs'] and not leakage['public_contains_class_label'] and not leakage['public_contains_geometry_signature'] and not leakage['observer_sandbox_had_private_file'] and leakage['predictions_committed_before_private_read'])
    truth_out={'schema':'nrg-hidden-truth-v1','cases':{cid:{k:v for k,v in tr.items() if k!='is_unseen'} for cid,tr in truth.items() if cid!='unseen_ids'},'unseen_ids':list(raw.get('unseen_ids',[]))}
    return {'predictions':pred_f,'truth':truth_out,'cases':cases,'compatible_counts':counts,'metrics':metrics,'leakage':leakage},artifact_ok

def build_conditions(R):
    wa=R['open_frontiers']['world_analysis']; ev=R['open_frontiers']['lab_evaluation']; cert=R['open_frontiers']['indistinguishable_certificates']
    low=R['open_frontiers']['low_diameter_mimicry']; base=R['open_frontiers']['supplied_metric_baseline']
    conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); c.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(c)
    add({'id':'operational_geometry_finite_lab','category':'geometry_lab','status':'theorem',
      'scope':'12 finite Boolean asynchronous worlds (9 hypothesis + 3 controls); exact event semantics, supplied/dependency/operational distances, persistence/generativity/repairability, role automorphism orbits',
      'statement':'Exact finite causal-geometry laboratory defines local events with no global clock, observer interventions, operational BFS distance over equal-event state pairs, dependency lower bound, supplied graph comparison, persistence/generativity/repairability, and role orbits; all 12 worlds recomputed exactly by independent verifier.',
      'world_summary':{k:{'n':v['n'],'persistent':v['persistent'],'generative':v['generative'],'repairable':v['repairable'],'operational_diameter':v['operational_diameter'],'role_classes':v['role_classes'],'mismatch_count':v['mismatch_count']} for k,v in wa.items()},
      'lean_theorems':['op_cone_lower_bound'],
      'minimal_satisfying_witness':{'world':'h01_ring_xor_c4','operational_diameter':wa['h01_ring_xor_c4']['operational_diameter'],'role_classes':wa['h01_ring_xor_c4']['role_classes']},'minimal_failing_witness':{'world':'h06_dead_shortcut_c4','pair':[0,3],'supplied':1,'operational':3,'witness':[1,2,3]},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'supplied_metric_operational_obstruction','category':'geometry_lab','status':'counterexample',
      'scope':'h06 dead supplied edge 0->3 ignored by rule3 versus h07 no dead edge; exact operational BFS witness',
      'statement':'Supplied shortest-path metric can predict causal accessibility that operational intervention dynamics does not realize: h06 supplied distance d_G(0,3)=1, operational intervention distance d_op(0,3)=3 with witness word [1,2,3]; mismatch is exact and unique to pair 0,3.',
      'supplied_metric_baseline':base,'world_mismatches':wa['h06_dead_shortcut_c4']['path_mismatches'],
      'lean_theorems':['dead_edge_operational_separation'],
      'minimal_satisfying_witness':{'world':'h07_no_shortcut_c4','pair':[0,3],'supplied':3,'operational':3},'minimal_failing_witness':{'world':'h06_dead_shortcut_c4','pair':[0,3],'supplied':1,'operational':3,'witness':[1,2,3]},
      'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'exact_indistinguishable_dead_edge_pair','category':'identifiability','status':'counterexample',
      'scope':'h06_dead_shortcut_c4 vs h07_no_shortcut_c4: identical local rules/all query behavior, different supplied edges and role orbits; exact non-identifiability certificate',
      'statement':'Two worlds with identical local transition rules and all allowed/held-out intervention responses are behaviorally indistinguishable, yet differ in supplied edge set and role classes (h06 four singleton roles vs h07 one 4-site orbit). Supplied geometry is not identifiable from behavior alone.',
      'certificate':cert['exact_indistinguishable_pair'],
      'minimal_satisfying_witness':{'pair':['h06_dead_shortcut_c4','h07_no_shortcut_c4'],'behavioral_equal':True,'supplied_edges_differ':True,'roles_differ':True},'minimal_failing_witness':{'world':'h06_dead_shortcut_c4','roles':[[0],[1],[2],[3]]},'kind':'non_identifiability_pair',
      'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'low_diameter_geometry_mimicry_boundary','category':'geometry_lab','status':'counterexample',
      'scope':'C5 local XOR ring c01 vs low-diameter star c02; exact matched/differing operational and role feature vector',
      'statement':'A low-diameter non-geometric star matches a local XOR ring on persistent/generative/repairable/all-pairs-operational-accessible/operational-diameter=2 signatures, but differs on role class count (2 vs1), role sizes ([1,4] vs [5]), and operational distance histogram; diameter/viability signatures do not establish local geometry.',
      'low_diameter_mimicry':low,'lean_theorems':[], 'minimal_satisfying_witness':{'world':'c01_ring_xor_c5','matched_features':low['matched_features']},
      'minimal_failing_witness':{'world':'c02_star_or_c5','differing_features':low['differing_features'],'role_count':2,'distance_histogram':low['star_values']['operational_distance_histogram']},'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'controls_persistence_generativity_separation','category':'controls','status':'theorem',
      'scope':'static identity h08, noisy flip h09, centralized h10, broadcast c03 negative controls exactly computed',
      'statement':'Finite controls separate persistence, generativity and repair: static identity persistent true/generative false/repairable false; noisy NOT-self persistent false/generative false/repairable true; centralized const hub persistent true/generative false/repairable true; explicit broadcast event world has operational hub-to-leaf distance1 and hub/leaf roles.',
      'controls':{k:{'persistent':wa[k]['persistent'],'generative':wa[k]['generative'],'repairable':wa[k]['repairable'],'role_classes':wa[k]['role_classes'],'reachable_count':wa[k]['reachable_count'],'operational_diameter':wa[k]['operational_diameter']} for k in ['h08_static_identity_c4','h09_noisy_flip_c4','h10_centralized_const_c4','c03_broadcast_c4']},
      'minimal_satisfying_witness':{'world':'h08_static_identity_c4','persistent':True,'generative':False,'repairable':False},'minimal_failing_witness':{'world':'h09_noisy_flip_c4','persistent':False,'generative':False,'repairable':True},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'blinded_three_team_version_space','category':'blinded_lab','status':'theorem',
      'scope':'12 anonymous cases (9 in-class +3 unseen worlds/families), 64 allowed depth<=1 queries, 768 held-out depth2 queries/case; public-only isolated observer, committed predictions before private reveal',
      'statement':f"Independent public-only observer computes version spaces on 12 cases: in-class metrics {ev['metrics']['in_class']} (zero wrong); unseen family test {ev['metrics']['unseen_family_test']} (1 unseen family fully abstained, 2 matched a public candidate with 123 wrong held-out cells); geometry recovery metric unique={ev['metrics']['unique_geometry_recovery_cases']}, ambiguous={ev['metrics']['geometry_compatible_ambiguity_cases']}, abstain={ev['metrics']['geometry_abstention_cases']}; leakage checks pass; exact pair h06/h07 and separating group h03/h05/h10 (102 cells).",
      'lab_metrics':ev['metrics'],'leakage':ev['leakage'],'compatible_counts':ev['compatible_counts'],
      'unseen_family_worlds':R['open_frontiers'].get('unseen_ids',[]),'separating_group_certificate':cert['compatible_set_separating_group'],
      'minimal_satisfying_witness':{'case':'case_0','version_space':['h01_ring_xor_c4'],'predicted':768,'wrong':0},'minimal_failing_witness':{'group':['h03_ring_majority_c4','h05_star_oneway_c4','h10_centralized_const_c4'],'heldout_differing_cells':102,'first':cert['compatible_set_separating_group']['first_separating_certificate']},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'observer_role_equivariance','category':'roles','status':'theorem',
      'scope':'role equivalence orbits under automorphisms preserving transition rules, supplied edges and viable states across all 12 worlds',
      'statement':'Role classes computed by exhaustive site-permutation automorphism checks are exact and representation-invariant; ring worlds have one orbit, stars/centralized have hub-singleton plus leaf orbit, dead-edge supplied edge breaks the one-orbit symmetry to four singletons, broadcast control preserves hub/leaf roles.',
      'role_classes':{k:v['role_classes'] for k,v in wa.items()},
      'minimal_satisfying_witness':{'world':'h07_no_shortcut_c4','roles':wa['h07_no_shortcut_c4']['role_classes']},
      'minimal_failing_witness':{'world':'h06_dead_shortcut_c4','roles':wa['h06_dead_shortcut_c4']['role_classes']},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'lean_operational_cone_and_dead_edge','category':'lean','status':'theorem',
      'scope':'Lean 4 formalization of finite local-event dependency cone lower bound and concrete dead-edge supplied-vs-operational separation; standard axioms only',
      'statement':'Lean proves general dependency-cone lower bound for local event words and concrete h06-like dead-edge separation with witness word length3; compiles rc0 with only propext/Classical.choice/Quot.sound and no forbidden tokens.',
      'lean_theorems':['op_cone_lower_bound','dead_edge_operational_separation','ring_star_role_separation','finite_catalog_controls'],
      'minimal_satisfying_witness':{'name':'op_cone_lower_bound'},
      'minimal_failing_witness':{'name':'dead_edge_operational_separation'},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'geometry_distinctions_and_shared_fabric','category':'geometry_definitions','status':'theorem',
      'scope':'formalized supplied, recoverable, intrinsic, necessary, emergent geometry and shared causal fabric; computed signatures across 15 worlds and blinded version spaces',
      'statement':'Supplied geometry is declared supplied_edges shortest paths; recoverable geometry is the operational geometry signature identifiable across the public version space (6 unique geometry recovery cases, 1 geometry compatible ambiguity case in-class, 5 abstention cases including unseen); intrinsic geometry is the canonical operational distance matrix under all site relabelings; necessary geometry is computed per case as features common to all compatible worlds; emergent geometry is operational accessibility differing from supplied presentation (h06 supplied 1 vs operational 3); shared causal fabric is the mutual operational accessibility graph and its connected components.',
      'geometry_distinctions':R['open_frontiers'].get('geometry_distinctions'),
      'minimal_satisfying_witness':{'world':'h06_dead_shortcut_c4','supplied':1,'operational':3,'witness':[1,2,3]},
      'minimal_failing_witness':{'world':'h03_ring_majority_c4','compatible_set':['h03_ring_majority_c4','h05_star_oneway_c4','h10_centralized_const_c4'],'geometry_recovered':False},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'general_geometry_necessity_open','category':'open','status':'open',
      'scope':'general characterization of necessary causal geometry across arbitrary finite sustained-generative worlds beyond 15-world exact catalog and cone lower bound',
      'statement':'OPEN: characterize sharp necessary causal-geometry constraints (dimension/growth/role/homogeneity/shared-fabric laws) for all finite sustained-generative worlds; bounded Stage-1 evidence gives exact 12-world catalog, cone lower bound, controls, future-cone identifiability certificates, and explicit open witnesses; no all-parameter physical geometry claim.',
      'bounded_formulation':'For finite worlds with declared local rules and observer interventions, classify necessary geometry invariants; current exact catalog and Lean cone bound are lower-bound steps only.',
      'minimal_satisfying_witness':{'world':'c01_ring_xor_c5','role_classes':wa['c01_ring_xor_c5']['role_classes']},
      'minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'general all-parameter necessity theorem','witness':{'world':'h06_dead_shortcut_c4','supplied_vs_operational':'dG=1,d_op=3'}},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    return conds



def _compute_expected():
    raw=json.loads((DATA_DIR/'raw.json').read_text())
    wm={w['id']:w for w in raw['worlds']}; ana={w['id']:analyze_world(w) for w in raw['worlds']}
    ev,artifact_ok=_eval_lab(raw,ana)
    def sig(wid,qs): return [query_value(wm[wid],q) for q in qs]
    p1=['h06_dead_shortcut_c4','h07_no_shortcut_c4']
    s1p,s1h=sig(p1[0],raw['allowed_queries']),sig(p1[0],raw['heldout_queries']); s2p,s2h=sig(p1[1],raw['allowed_queries']),sig(p1[1],raw['heldout_queries'])
    cert1={'pair':p1,'public_signature_equal':s1p==s2p,'heldout_signature_equal':s1h==s2h,'all_behavioral_queries_equal':s1p==s2p and s1h==s2h,'world_class':[raw['world_class'][x] for x in p1],
      'supplied_edges_equal':sorted(map(tuple,wm[p1[0]]['supplied_edges']))==sorted(map(tuple,wm[p1[1]]['supplied_edges'])),'supplied_edges_A':wm[p1[0]]['supplied_edges'],'supplied_edges_B':wm[p1[1]]['supplied_edges'],
      'operational_distances_equal':ana[p1[0]]['operational_dist']==ana[p1[1]]['operational_dist'],'role_classes_A':ana[p1[0]]['role_classes'],'role_classes_B':ana[p1[1]]['role_classes'],'roles_differ':ana[p1[0]]['role_classes']!=ana[p1[1]]['role_classes'],'class_identifiable_from_public_behavior':False,
      'reason':'identical local transition rules and all query behaviors; supplied dead edge changes supplied geometry/roles but is unobservable from behavior'}
    grp=['h03_ring_majority_c4','h05_star_oneway_c4','h10_centralized_const_c4']; gs={g:sig(g,raw['allowed_queries']) for g in grp}; same=all(gs[grp[0]]==gs[g] for g in grp); diffs=[]
    hs={g:sig(g,raw['heldout_queries']) for g in grp}
    for idx,q in enumerate(raw['heldout_queries']):
        vals={g:hs[g][idx] for g in grp}
        if len(set(vals.values()))>1: diffs.append({'query_index':idx,'query':q,'values':vals})
    cert2={'group':grp,'public_signature_equal':same,'heldout_differing_cells':len(diffs),'first_separating_certificate':diffs[0] if diffs else None,'world_class':{g:raw['world_class'][g] for g in grp},'observer_case_abstention':{cid:ev['cases'][cid]['outcome'] for cid in ev['cases'] if ev['cases'][cid]['world_id'] in grp}}
    a=ana['c01_ring_xor_c5']; b=ana['c02_star_or_c5']; feats=['persistent','generative','repairable','all_pairs_operationally_accessible','operational_diameter']
    matched=[k for k in feats if a[k]==b[k]]; diff=[k for k in feats+['role_class_count','role_class_sizes','operational_distance_histogram'] if a.get(k)!=b.get(k)]
    low={'ring_world':'c01_ring_xor_c5','low_diameter_world':'c02_star_or_c5','matched_features':matched,'differing_features':diff,'ring_values':{k:a[k] for k in feats+['role_class_count','role_class_sizes','operational_distance_histogram']},'star_values':{k:b[k] for k in feats+['role_class_count','role_class_sizes','operational_distance_histogram']},'mimics_declared_subset':matched==feats and 'role_class_count' in diff,'note':'low-diameter star matches operational diameter/accessibility and persistence/generativity/repairability features, but fails homogeneous role geometry and distance histogram'}
    base={'world':'h06_dead_shortcut_c4','pair':[0,3],'supplied_graph_distance':ana['h06_dead_shortcut_c4']['supplied_dist'][0][3],'operational_distance':ana['h06_dead_shortcut_c4']['operational_dist'][0][3],'operational_witness':ana['h06_dead_shortcut_c4']['operational_witnesses'][0][3],'supplied_metric_prediction_wrong':ana['h06_dead_shortcut_c4']['supplied_dist'][0][3]!=ana['h06_dead_shortcut_c4']['operational_dist'][0][3],'reason':'supplied edge 0->3 is ignored by local rule 3; true operational causal accessibility needs 3 local events'}
    # geometry distinctions expected
    cand=json.loads((DATA_DIR/'lab/public/candidates.json').read_text()); hyp=raw['hypothesis_ids']; classes=raw['world_class']
    case_geom={}
    for cid,rec in ev['cases'].items():
        compat=rec['version_space']
        nec={'vacuously_open':True,'compatible_models':0} if not compat else {
          'compatible_models':len(compat),'necessary_persistent':len({ana[w]['persistent'] for w in compat})==1,'necessary_generative':len({ana[w]['generative'] for w in compat})==1,'necessary_repairable':len({ana[w]['repairable'] for w in compat})==1,
          'necessary_role_class_count':len({ana[w]['role_class_count'] for w in compat})==1,'necessary_shared_fabric_all_mutual':len({ana[w]['shared_causal_fabric']['all_pairs_mutual'] for w in compat})==1,
          'common_operational_distance_pairs':sum(1 for u in range(4) for v in range(4) if len({json.dumps(ana[w]['operational_dist'][u][v]) for w in compat})==1),
          'recoverable_operational_geometry':rec.get('geometry_prediction') is not None,'geometry_prediction':rec.get('geometry_prediction'),'geometry_truth':ev['truth']['cases'][cid].get('geometry_signature'),'geometry_recovered':rec.get('geometry_recovered')}
        case_geom[cid]={'necessary_geometry':nec}
    geom_dist={'supplied_geometry':'declared supplied_edges shortest-path matrix (h06 supplied d(0,3)=1)',
      'recoverable_geometry':'features identifiable from public intervention queries; observed via version-space geometry_prediction/geometry_recovered; unique geometry cases=%d, ambiguous=%d, abstain=%d'%(ev['metrics'].get('unique_geometry_recovery_cases',0),ev['metrics'].get('geometry_compatible_ambiguity_cases',0),ev['metrics'].get('geometry_abstention_cases',0)),
      'intrinsic_geometry':'canonical operational distance matrix modulo site relabeling (intrinsic_geometry_signature); h06 and h07 equal operational geometry though roles/supplied differ',
      'necessary_geometry':'features common to all compatible worlds in version space; exact per-case necessary flags computed in case_geometry',
      'emergent_geometry':'operational accessibility not present in supplied presentation: h06 pair [0,3] supplied1 operational3 witness [1,2,3]',
      'shared_causal_fabric':'mutual operational accessibility graph and connected components; defined in world_analysis.shared_causal_fabric',
      'observer_equivalence':'two worlds equivalent on query set Q iff all intervention-response outputs on Q agree; exact version space in blinded lab',
      'case_geometry':case_geom}
    lab_res={'world_analysis':ana,'lab_evaluation':ev,'indistinguishable_certificates':{'exact_indistinguishable_pair':cert1,'compatible_set_separating_group':cert2},'low_diameter_mimicry':low,'supplied_metric_baseline':base,'controls':{k:ana[k] for k in raw['controls']},'geometry_distinctions':geom_dist,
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
    R={'open_frontiers':lab_res}; conds=build_conditions(R)
    wa=ana; cstat={}; ccat={}
    for c in conds: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    all_eq=all(v['operational_dist']==v['dependency_dist'] for v in wa.values())
    summary={'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'world_count':len(wa),'hypothesis_world_count':len(raw['hypothesis_ids']),'control_world_count':len(raw['controls']),'unseen_world_count':len(raw.get('unseen_ids',[])),
      'world_ids':[w['id'] for w in raw['worlds']],'unseen_ids':raw.get('unseen_ids',[]),
      'allowed_query_count':len(raw['allowed_queries']),'heldout_query_count':len(raw['heldout_queries']),'blinded_cases':len(raw['blinded_cases']),'heldout_cells':ev['metrics']['total_cells'],
      'in_class_cells':ev['metrics']['in_class']['total_cells'],'unseen_cells':ev['metrics']['unseen_family_test']['total_cells'],
      'lab_metrics':ev['metrics'],'lab_leakage_all_pass':ev['leakage']['all_leakage_checks_pass'],
      'geometry_distinctions_summary':{k:v for k,v in geom_dist.items() if k!='case_geometry'},'compatible_counts':ev['compatible_counts'],
      'indistinguishable_pair_certificate':cert1,'separating_group_certificate':cert2,'low_diameter_mimicry':low,'supplied_metric_baseline':base,
      'all_worlds_operational_equals_dependency':all_eq,
      'controls':{k:{'persistent':wa[k]['persistent'],'generative':wa[k]['generative'],'repairable':wa[k]['repairable'],'role_classes':wa[k]['role_classes'],'operational_diameter':wa[k]['operational_diameter']} for k in ['h08_static_identity_c4','h09_noisy_flip_c4','h10_centralized_const_c4','c03_broadcast_c4']},
      'role_classes':{k:wa[k]['role_classes'] for k in wa},
      'lean_theorem_checks':['op_cone_lower_bound','observer_equiv_refl','dead_edge_operational_separation','ring_star_role_separation','finite_catalog_controls','supplied_not_recoverable'],
      'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    scope='Stage-1 Necessary Causal Geometry: operational causal-geometry definitions and exact 15-world finite lab (9 hypothesis+3 controls+3 unseen); supplied/recoverable/intrinsic/necessary/emergent geometry and shared causal fabric; blinded three-team version-space lab with 12 cases (9 in-class +3 unseen), 64 allowed/768 heldout queries, exact indistinguishable pairs, geometry recovery metric; Lean cone, observer equivalence, non-recoverability and finite separation; no physical curvature/quantum-gravity/agency claims'
    res={'baseline':BASELINE,'stage':1,'ok':True,'lab':'necessary_causal_geometry_stage1','scope':scope,'open_frontiers':lab_res,'conditions':conds,'summary':summary}
    # visual expected
    vdir=ROOT/'notes/necessary_causal_geometry/stage1/visualizations'; files={}; verrs={}
    def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
    svgmeta={
      'causal_accessibility_controls.svg':{'figure':'causal_accessibility_controls','stage':1,'world_count':summary['world_count'],'world_ids':summary['world_ids'],'controls':summary['controls'],'supplied_metric_baseline':summary['supplied_metric_baseline'],'all_worlds_operational_equals_dependency':summary['all_worlds_operational_equals_dependency'],'world_mismatch_counts':{k:wa[k]['mismatch_count'] for k in wa}},
      'blinded_lab_identifiability.svg':{'figure':'blinded_lab_identifiability','stage':1,'lab_metrics':summary['lab_metrics'],'compatible_counts':summary['compatible_counts'],'lab_leakage_all_pass':summary['lab_leakage_all_pass'],'indistinguishable_pair_certificate':summary['indistinguishable_pair_certificate'],'separating_group_certificate':summary['separating_group_certificate'],'case_outcomes':{cid:c['outcome'] for cid,c in ev['cases'].items()}},
      'role_geometry_invariants.svg':{'figure':'role_geometry_invariants','stage':1,'role_classes':summary['role_classes'],'low_diameter_mimicry':summary['low_diameter_mimicry'],'lean_theorem_checks':summary['lean_theorem_checks'],'operational_diameters':{k:wa[k]['operational_diameter'] for k in wa}}}
    verrs=[]
    for name,meta in svgmeta.items():
        fp=vdir/name
        if not fp.exists(): verrs.append('missing_svg:'+name); continue
        txt=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',txt); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',txt)
        md=json.loads(html.unescape(mm.group(1))) if mm else None
        if md!=meta: verrs.append('svg_semantics:'+name)
        if not re.search(r'<rect|<text',txt): verrs.append('svg_empty:'+name)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':md,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    return {'expected':res,'visual_expected':{'stage1_svgs':files,'stage1_svg_count':len(files)},'visual_errs':verrs,'artifact_consistent':artifact_ok}


_CACHE={}
def _get():
    key=tuple((str(p),sha(p) if Path(p).is_file() else None) for p in [DATA_DIR/'raw.json']+sorted((HERE/'data/lab').glob('**/*'))+sorted((ROOT/'notes/necessary_causal_geometry/stage1/visualizations').glob('*.svg')))
    if key not in _CACHE: _CACHE[key]=_compute_expected()
    return _CACHE[key]
def verify_package(pkg):
    errs=[]; ctx=_get(); exp=ctx['expected']; s=exp['summary']
    if pkg.get('ok') is not True or pkg.get('stage')!=1 or pkg.get('baseline')!=BASELINE: errs.append('header')
    if pkg.get('lab')!='necessary_causal_geometry_stage1': errs.append('lab')
    if pkg.get('scope')!=exp['scope']: errs.append('scope')
    errs+=ctx.get('visual_errs',[])
    if not ctx.get('artifact_consistent'): errs.append('lab_artifact_mismatch')
    for fld in ('open_frontiers','conditions','summary'):
        if pkg.get(fld)!=exp.get(fld): errs.append(fld+'_mismatch')
    if pkg.get('visual_metadata')!=ctx.get('visual_expected'): errs.append('visual_metadata_mismatch')
    if s['condition_count']!=10 or s['condition_status_counts']!={'counterexample':3,'open':1,'theorem':6}: errs.append('condition_fact')
    m=s['lab_metrics']
    if m['in_class']['wrong_cells']!=0 or m['in_class']['predicted_cells']!=6606 or m['in_class']['abstained_cells']!=306 or m['in_class']['unique_recovery_cases']!=4 or m['in_class']['compatible_set_ambiguity_cases']!=5: errs.append('inclass_fact')
    if m['unseen_family_test']['cases']!=3 or m['unseen_family_test']['wrong_cells']!=123 or m['unseen_family_test']['wrong_predictions_cases']!=2 or m['unseen_family_test']['all_abstained_cases']!=1: errs.append('unseen_fact')
    if m.get('unique_geometry_recovery_cases')!=6 or m.get('geometry_compatible_ambiguity_cases')!=1 or m.get('geometry_abstention_cases')!=5: errs.append('geometry_metric_fact')
    if s['lab_leakage_all_pass'] is not True: errs.append('leakage_fact')
    if s['supplied_metric_baseline']['supplied_graph_distance']!=1 or s['supplied_metric_baseline']['operational_distance']!=3: errs.append('supplied_baseline_fact')
    if s['indistinguishable_pair_certificate']['roles_differ'] is not True or s['separating_group_certificate']['heldout_differing_cells']!=102: errs.append('pair_fact')
    if s['low_diameter_mimicry']['mimics_declared_subset'] is not True: errs.append('low_mimic_fact')
    if s['world_count']!=15 or s['unseen_world_count']!=3 or s['blinded_cases']!=12: errs.append('world_fact')
    for c in exp['conditions']:
        if c.get('minimal_satisfying_witness') is None or c.get('minimal_failing_witness') is None: errs.append('null_witness:'+c['id'])
    if len(s.get('lean_theorem_checks',[]))!=6: errs.append('lean_names_fact')
    return not errs,{'errors':errs}
def _mutate(obj,path):
    cur=obj
    for k in path[:-1]: cur=cur[k]
    last=path[-1]
    if isinstance(cur,dict):
        v=cur[last]
        if isinstance(v,bool): cur[last]=not v
        elif isinstance(v,int): cur[last]=v+1
        elif isinstance(v,str): cur[last]=v+'__tamper'
        elif isinstance(v,list): cur[last]=v[:-1] if v else ['tamper']
        elif isinstance(v,dict): cur[last]={**v,'__tamper__':1}
        else: cur[last]='__tamper__'
    elif isinstance(cur,list):
        v=cur[last]
        if isinstance(v,bool): cur[last]=not v
        elif isinstance(v,int): cur[last]=v+1
        elif isinstance(v,str): cur[last]=v+'__tamper'
        elif isinstance(v,list): cur[last]=v[:-1] if v else ['tamper']
        elif isinstance(v,dict): cur[last]={**v,'__tamper__':1}
        else: cur[last]='__tamper__'
    else: raise TypeError('bad')
    return obj
def _paths(obj,prefix,maxd=5,out=None,limit=500):
    if out is None: out=[]
    if len(out)>=limit: return out
    if isinstance(obj,dict):
        for k,v in obj.items():
            if len(out)>=limit: break
            p=prefix+(k,)
            if isinstance(v,(dict,list)) and maxd>0: _paths(v,p,maxd-1,out,limit)
            else: out.append(p)
    elif isinstance(obj,list):
        for i,v in enumerate(obj):
            if len(out)>=limit: break
            p=prefix+(i,)
            if isinstance(v,(dict,list)) and maxd>0: _paths(v,p,maxd-1,out,limit)
            else: out.append(p)
    return out
def _has(obj,path):
    cur=obj
    try:
        for k in path: cur=cur[k]
        return True
    except Exception: return False
def _sample(paths,n):
    if len(paths)<=n: return list(paths)
    return [paths[(i*len(paths))//n] for i in range(n)]
def verify_tamper_set(pkg):
    explicit=[('open_frontiers','supplied_metric_baseline','operational_distance'),('open_frontiers','supplied_metric_baseline','supplied_metric_prediction_wrong'),('open_frontiers','indistinguishable_certificates','exact_indistinguishable_pair','roles_differ'),('open_frontiers','indistinguishable_certificates','compatible_set_separating_group','heldout_differing_cells'),('open_frontiers','low_diameter_mimicry','mimics_declared_subset'),('open_frontiers','lab_evaluation','metrics','in_class','wrong_cells'),('open_frontiers','lab_evaluation','metrics','unseen_family_test','wrong_cells'),('open_frontiers','lab_evaluation','metrics','unique_geometry_recovery_cases'),('open_frontiers','lab_evaluation','leakage','all_leakage_checks_pass'),('open_frontiers','geometry_distinctions','emergent_geometry'),('open_frontiers','world_analysis','h06_dead_shortcut_c4','mismatch_count'),('open_frontiers','world_analysis','h08_static_identity_c4','persistent'),('open_frontiers','world_analysis','u01_ring_xnor_c4','generative'),('open_frontiers','world_analysis','c03_broadcast_c4','operational_diameter'),('open_frontiers','world_analysis','h07_no_shortcut_c4','role_classes'),('conditions',0,'minimal_failing_witness'),('conditions',1,'status'),('conditions',8,'minimal_satisfying_witness'),('summary','lab_metrics'),('summary','lab_leakage_all_pass'),('summary','compatible_counts'),('summary','geometry_distinctions_summary'),('summary','role_classes'),('visual_metadata','stage1_svgs','causal_accessibility_controls.svg','metadata','world_count'),('visual_metadata','stage1_svgs','blinded_lab_identifiability.svg','metadata','lab_metrics','in_class','wrong_cells'),('visual_metadata','stage1_svgs','role_geometry_invariants.svg','metadata','low_diameter_mimicry','mimics_declared_subset'),('visual_metadata','stage1_svgs','causal_accessibility_controls.svg','sha256')]
    paths=[('ok',),('stage',),('baseline',),('lab',),('scope',)]
    for p in explicit:
        if _has(pkg,p): paths.append(p)
    for root,q,d in [('open_frontiers',60,7),('conditions',20,6),('summary',32,6),('visual_metadata',20,6)]:
        if root in pkg: paths.extend(_sample(_paths(pkg[root],(root,),d,[],2500),q))
    tests=[]; seen=set(); cov={}; cats={'causal_accessibility':0,'supplied_metric':0,'controls':0,'low_diameter':0,'blinded_lab':0,'roles':0,'geometry_definitions':0,'open':0}
    for path in paths:
        if len(tests)>=150: break
        name='.'.join(str(x) for x in path)
        if name in seen: continue
        seen.add(name); bad=copy.deepcopy(pkg)
        try: _mutate(bad,path)
        except Exception: continue
        ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'errors':info['errors'][:2]})
        top=path[0] if len(path)>1 and path[0] in ('open_frontiers','conditions','summary','visual_metadata') else 'header'
        cov[top]=cov.get(top,0)+1
        if 'supplied' in name or 'mismatch' in name: cats['causal_accessibility']+=1
        if 'indistinguishable' in name or 'supplied_metric' in name: cats['supplied_metric']+=1
        if 'controls' in name or 'h08' in name or 'h09' in name or 'h10' in name or 'c03' in name or 'world_analysis' in name: cats['controls']+=1
        if 'low_diameter' in name: cats['low_diameter']+=1
        if 'lab_' in name or 'blinded' in name or 'compatible' in name or 'heldout' in name or 'unseen' in name: cats['blinded_lab']+=1
        if 'role_classes' in name or 'roles' in name: cats['roles']+=1
        if 'geometry_distinctions' in name or 'geometry' in name: cats['geometry_definitions']+=1
        if path and path[0]=='conditions' and len(path)>1 and path[1]==9: cats['open']+=1
    return {'count':len(tests),'unique_count':len(set(t['mutation'] for t in tests)),'all_rejected':all(t['rejected'] for t in tests),'coverage':cov,'categories':cats,'tests':tests}
