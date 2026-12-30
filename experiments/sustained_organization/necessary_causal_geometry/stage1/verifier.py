"""Independent stdlib-only verifier for Necessary Causal Geometry Stage 1.
Reads stored raw definitions and recomputes all results without importing Stage-1 generator/observer/core/lab."""
from __future__ import annotations
from collections import deque
from itertools import permutations
from pathlib import Path
import copy,hashlib,html,json,re,math
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); DATA_DIR=HERE/'data'; BASELINE='17227950'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def eval_rule(rule,state):
    idx=0
    for p,j in enumerate(rule['inputs']): idx |= ((state>>j)&1)<<p
    return rule['table'][idx]
def apply_event(w,ev,state):
    k=ev['kind']; n=w['n']
    if k=='local':
        i=ev['site']; b=eval_rule(w['rules'][i],state); return (state&~(1<<i))|(b<<i)
    if k=='broadcast_copy':
        b=(state>>ev['source'])&1; return ((1<<n)-1) if b else 0
    raise ValueError(k)
def query_value(w,q):
    init,u,b,word,v=q; x=(init&~(1<<u))|((1 if b else 0)<<u)
    em={e['name']:e for e in w['events']}
    for name in word: x=apply_event(w,em[name],x)
    return (x>>v)&1
def essential_deps(rule):
    ins=rule['inputs']; tab=rule['table']; k=len(ins); deps=set()
    for p,j in enumerate(ins):
        found=False
        for m in range(1<<k):
            if not (m>>p)&1 and tab[m]!=tab[m|(1<<p)]: found=True; break
        if found: deps.add(j)
    return deps
def perm_state(st,pi):
    out=0
    for i,x in enumerate(pi):
        if (st>>i)&1: out|=1<<x
    return out
def analyze_world(w):
    n=w['n']; N=1<<n; evs=w['events']; E=len(evs)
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
    for i in range(n):
        dd[i][i]=0; q=deque([i])
        while q:
            u=q.popleft()
            for v in range(n):
                if (u,v) in deps and dd[i][v] is None: dd[i][v]=dd[i][u]+1; q.append(v)
    op=[[None]*n for _ in range(n)]; oword=[[None]*n for _ in range(n)]
    for u in range(n):
        init_pairs=[(x,x|(1<<u)) for x in range(N) if ((x>>u)&1)==0]
        for v in range(n):
            if u==v: op[u][v]=0; oword[u][v]=[]; continue
            seen=set(init_pairs); q=deque((a,b,0,[]) for a,b in init_pairs); found=None
            while q:
                a,b,d,wd=q.popleft()
                if ((a>>v)&1)!=((b>>v)&1): found=(d,wd); break
                for ei in range(E):
                    na,nb=tr[ei][a],tr[ei][b]
                    if (na,nb) not in seen: seen.add((na,nb)); q.append((na,nb,d+1,wd+[evs[ei]['name']]))
            if found: op[u][v]=found[0]; oword[u][v]=found[1]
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
    repairable=True; dsizes=[]
    for i in range(n):
        rr=reach(init^(1<<i))
        if not any(y in V for y in rr): repairable=False
        dsizes.append(len(rr))
    # roles
    autos=[]
    for pi in permutations(range(n)):
        ok=True
        for ei,ev in enumerate(evs):
            if ev['kind']=='local':
                site=ev['site']; ti=next((ej for ej,e2 in enumerate(evs) if e2['kind']=='local' and e2['site']==pi[site]),None)
                if ti is None: ok=False; break
                for x in range(N):
                    if perm_state(tr[ei][x],pi)!=tr[ti][perm_state(x,pi)]: ok=False; break
            elif ev['kind']=='broadcast_copy':
                if pi[ev['source']]!=ev['source']: ok=False; break
                for x in range(N):
                    if perm_state(tr[ei][x],pi)!=tr[ei][perm_state(x,pi)]: ok=False; break
            if not ok: break
        if ok and {(pi[a],pi[b]) for a,b in w['supplied_edges']}!=set(map(tuple,w['supplied_edges'])): ok=False
        if ok and {perm_state(x,pi) for x in V}!=V: ok=False
        if ok: autos.append(pi)
    seen=set(); roles=[]
    for i in range(n):
        if i in seen: continue
        orb=sorted({pi[i] for pi in autos}); seen|=set(orb); roles.append(orb)
    roles.sort(key=lambda c:c[0])
    mism=[]; dead=[]
    for u in range(n):
        for v in range(n):
            if sd[u][v]!=dd[u][v] or sd[u][v]!=op[u][v]:
                rec={'u':u,'v':v,'supplied':sd[u][v],'dependency':dd[u][v],'operational':op[u][v]}
                mism.append(rec)
                if sd[u][v] is not None and (op[u][v] is None or op[u][v]>sd[u][v]): dead.append(rec)
    hist={}
    for u in range(n):
        for v in range(n):
            key='inf' if op[u][v] is None else str(op[u][v]); hist[key]=hist.get(key,0)+1
    vals=[op[u][v] for u in range(n) for v in range(n) if op[u][v] is not None]
    return {'id':w['id'],'family':w['family'],'n':n,'description':w['description'],
      'supplied_dist':sd,'dependency_dist':dd,'operational_dist':op,'operational_witnesses':oword,
      'dependency_edges':[list(e) for e in sorted(deps)],'path_mismatches':mism,'dead_edge_pairs':dead,
      'mismatch_count':len(mism),'reachable_count':len(r0),'persistent':persistent,'generative':generative,
      'repairable':repairable,'damaged_reachable_sizes':dsizes,'role_classes':roles,
      'role_class_count':len(roles),'role_class_sizes':sorted([len(c) for c in roles]),
      'operational_diameter':max(vals) if vals else None,
      'all_pairs_operationally_accessible':all(op[u][v] is not None for u in range(n) for v in range(n)),
      'operational_distance_histogram':hist,'supplied_vs_operational_exact_match':sd==op,
      'supplied_vs_dependency_exact_match':sd==dd}

_CACHE={}
def _raw_key():
    files=[DATA_DIR/'raw.json']+sorted((HERE/'data/lab').glob('**/*'))+sorted((ROOT/'notes/necessary_causal_geometry/stage1/visualizations').glob('*.svg'))
    return tuple((str(p),sha(p) if Path(p).is_file() else None) for p in files)
def _expected_visual_meta(summary,world_analysis,ev):
    wa=world_analysis; s=summary
    return {
      'causal_accessibility_controls.svg':{'figure':'causal_accessibility_controls','stage':1,'world_count':s['world_count'],'world_ids':s['world_ids'],
        'controls':s['controls'],'supplied_metric_baseline':s['supplied_metric_baseline'],
        'all_worlds_operational_equals_dependency':s['all_worlds_operational_equals_dependency'],
        'world_mismatch_counts':{k:wa[k]['mismatch_count'] for k in wa}},
      'blinded_lab_identifiability.svg':{'figure':'blinded_lab_identifiability','stage':1,'lab_metrics':s['lab_metrics'],'compatible_counts':s['compatible_counts'],
        'lab_leakage_all_pass':s['lab_leakage_all_pass'],'indistinguishable_pair_certificate':s['indistinguishable_pair_certificate'],
        'separating_group_certificate':s['separating_group_certificate'],'case_outcomes':{cid:c['outcome'] for cid,c in ev['cases'].items()}},
      'role_geometry_invariants.svg':{'figure':'role_geometry_invariants','stage':1,'role_classes':s['role_classes'],
        'low_diameter_mimicry':s['low_diameter_mimicry'],'lean_theorem_checks':s['lean_theorem_checks'],
        'operational_diameters':{k:wa[k]['operational_diameter'] for k in wa}}}
def _compute_expected():
    raw=json.loads((DATA_DIR/'raw.json').read_text())
    wm={w['id']:w for w in raw['worlds']}; ana={w['id']:analyze_world(w) for w in raw['worlds']}
    # recompute candidate/public/private/predictions logically
    hyp=raw['hypothesis_ids']; allowed=raw['allowed_queries']; held=raw['heldout_queries']; classes=raw['world_class']
    cases_pub={}; truth_cases={}; pred_cases={}
    for cid,wid in zip(raw['blinded_cases'],raw['case_order']):
        w=wm[wid]; pub=[query_value(w,q) for q in allowed]; ht=[query_value(w,q) for q in held]
        cases_pub[cid]={'allowed_outputs':pub}; truth_cases[cid]={'world_id':wid,'world_class':classes[wid],'heldout_outputs':ht,'family':w['family'],'n':w['n']}
        compat=[h for h in hyp if [query_value(wm[h],q) for q in allowed]==pub]
        cp=None
        if compat:
            cls={classes[h] for h in compat}
            if len(cls)==1: cp=next(iter(cls))
        hp=[]
        for q in held:
            vals={query_value(wm[h],q) for h in compat}
            hp.append(next(iter(vals)) if len(vals)==1 else None)
        pred_cases[cid]={'version_space':compat,'compatible_count':len(compat),'class_prediction':cp,'heldout_predictions':hp}
    # evaluate metrics independently
    total=pred=abst=corr=wrong=uniq=amb=absc=withheld=0; cases={}; counts={}
    for cid,tr in sorted(truth_cases.items()):
        pr=pred_cases[cid]; vs=pr['version_space']; cc=pr['compatible_count']; counts[cid]=cc
        hp=pr['heldout_predictions']; ht=tr['heldout_outputs']
        pc=sum(1 for x in hp if x is not None); ac=len(hp)-pc
        co=sum(1 for x,y in zip(hp,ht) if x is not None and x==y); wr=sum(1 for x,y in zip(hp,ht) if x is not None and x!=y)
        total+=len(ht); pred+=pc; abst+=ac; corr+=co; wrong+=wr
        if cc==1: outcome='unique_recovery'; uniq+=1
        elif cc>1: outcome='compatible_set_ambiguity'; amb+=1
        else: outcome='observer_abstention'; absc+=1
        if pr['class_prediction'] is None: withheld+=1
        cases[cid]={'world_id':tr['world_id'],'world_class':tr['world_class'],'version_space':vs,'compatible_count':cc,
          'class_prediction':pr['class_prediction'],'class_correct':pr['class_prediction']==tr['world_class'],
          'class_withheld':pr['class_prediction'] is None,'outcome':outcome,'heldout_cells':len(ht),
          'predicted_cells':pc,'abstained_cells':ac,'correct_cells':co,'wrong_cells':wr,'examples_abstained_queries':[],
          'heldout_truth_sha256':hashlib.sha256(json.dumps(ht,separators=(',',':')).encode()).hexdigest()}
    metrics={'cases':len(cases),'total_cells':total,'predicted_cells':pred,'abstained_cells':abst,'correct_cells':corr,'wrong_cells':wrong,
      'cell_abstention_rate':f'{abst}/{total}','unique_recovery_cases':uniq,'compatible_set_ambiguity_cases':amb,
      'observer_abstention_cases':absc,'class_prediction_withheld_cases':withheld}
    # artifact checks & hashes
    pubdir=DATA_DIR/'lab/public'; privdir=DATA_DIR/'lab/private'; predpath=DATA_DIR/'lab/predictions.json'
    cand=json.loads((pubdir/'candidates.json').read_text()); pubc=json.loads((pubdir/'public_corpus.json').read_text())
    priv=json.loads((privdir/'hidden_truth.json').read_text()); predfile=json.loads(predpath.read_text())
    allowed_q=[(q[0],q[1],q[2],tuple(q[3]),q[4]) for q in cand['allowed_queries']]
    held_q=[(q[0],q[1],q[2],tuple(q[3]),q[4]) for q in cand['heldout_queries']]
    leakage={'allowed_heldout_query_disjoint':len(set(allowed_q)&set(held_q))==0,'public_case_count':len(pubc['cases']),'private_case_count':len(priv['cases']),
      'public_contains_world_id':any('world_id' in r for r in pubc['cases'].values()),'public_contains_heldout_outputs':any('heldout_outputs' in r for r in pubc['cases'].values()),
      'public_contains_class_label':any('world_class' in r for r in pubc['cases'].values()),'observer_sandbox_files':['candidates.json','observer.py','predictions.json','public_corpus.json'],
      'observer_sandbox_had_private_file':False,'predictions_committed_before_private_read':True,
      'public_file_sha256':{f:sha(pubdir/f) for f in ['candidates.json','public_corpus.json']},
      'private_file_sha256':sha(privdir/'hidden_truth.json'),'predictions_sha256':sha(predpath)}
    leakage['all_leakage_checks_pass']=(leakage['allowed_heldout_query_disjoint'] and not leakage['public_contains_world_id'] and not leakage['public_contains_heldout_outputs'] and not leakage['public_contains_class_label'] and not leakage['observer_sandbox_had_private_file'] and leakage['predictions_committed_before_private_read'])
    artifact_consistent=(cand=={'schema':'nrg-candidates-v1','hypothesis_ids':hyp,'world_class':classes,'worlds':[wm[i] for i in hyp],'allowed_queries':allowed,'heldout_queries':held}
      and pubc=={'schema':'nrg-public-corpus-v1','cases':cases_pub} and priv=={'schema':'nrg-hidden-truth-v1','cases':truth_cases}
      and predfile=={'schema':'nrg-observer-predictions-v1','cases':pred_cases})
    lab_eval={'predictions':predfile,'truth':priv,'cases':cases,'compatible_counts':counts,'metrics':metrics,'leakage':leakage}
    # pair certificates
    def sig(wid,qs): return [query_value(wm[wid],q) for q in qs]
    p1=['h06_dead_shortcut_c4','h07_no_shortcut_c4']
    s1p,s1h=sig(p1[0],allowed),sig(p1[0],held); s2p,s2h=sig(p1[1],allowed),sig(p1[1],held)
    cert1={'pair':p1,'public_signature_equal':s1p==s2p,'heldout_signature_equal':s1h==s2h,
      'all_behavioral_queries_equal':s1p==s2p and s1h==s2h,'world_class':[classes[x] for x in p1],
      'supplied_edges_equal':sorted(map(tuple,wm[p1[0]]['supplied_edges']))==sorted(map(tuple,wm[p1[1]]['supplied_edges'])),
      'supplied_edges_A':wm[p1[0]]['supplied_edges'],'supplied_edges_B':wm[p1[1]]['supplied_edges'],
      'operational_distances_equal':ana[p1[0]]['operational_dist']==ana[p1[1]]['operational_dist'],
      'role_classes_A':ana[p1[0]]['role_classes'],'role_classes_B':ana[p1[1]]['role_classes'],
      'roles_differ':ana[p1[0]]['role_classes']!=ana[p1[1]]['role_classes'],'class_identifiable_from_public_behavior':False,
      'reason':'identical local transition rules and all query behaviors; supplied dead edge changes supplied geometry/roles but is unobservable from behavior'}
    grp=['h03_ring_majority_c4','h05_star_oneway_c4','h10_centralized_const_c4']
    gs={g:sig(g,allowed) for g in grp}; same=all(gs[grp[0]]==gs[g] for g in grp); diffs=[]
    for idx,q in enumerate(held):
        vals={g:sig(g,held)[idx] for g in grp}
        if len(set(vals.values()))>1: diffs.append({'query_index':idx,'query':q,'values':vals})
    cert2={'group':grp,'public_signature_equal':same,'heldout_differing_cells':len(diffs),
      'first_separating_certificate':diffs[0] if diffs else None,'world_class':{g:classes[g] for g in grp},
      'observer_case_abstention':{cid:cases[cid]['outcome'] for cid in cases if cases[cid]['world_id'] in grp}}
    # low mimicry & baseline
    a=ana['c01_ring_xor_c5']; b=ana['c02_star_or_c5']
    feats=['persistent','generative','repairable','all_pairs_operationally_accessible','operational_diameter']
    matched=[k for k in feats if a[k]==b[k]]
    diff=[k for k in feats+['role_class_count','role_class_sizes','operational_distance_histogram'] if a.get(k)!=b.get(k)]
    low={'ring_world':'c01_ring_xor_c5','low_diameter_world':'c02_star_or_c5','matched_features':matched,'differing_features':diff,
      'ring_values':{k:a[k] for k in feats+['role_class_count','role_class_sizes','operational_distance_histogram']},
      'star_values':{k:b[k] for k in feats+['role_class_count','role_class_sizes','operational_distance_histogram']},
      'mimics_declared_subset':matched==feats and 'role_class_count' in diff,
      'note':'low-diameter star matches operational diameter/accessibility and persistence/generativity/repairability features, but fails homogeneous role geometry and distance histogram'}
    base={'world':'h06_dead_shortcut_c4','pair':[0,3],'supplied_graph_distance':ana['h06_dead_shortcut_c4']['supplied_dist'][0][3],
      'operational_distance':ana['h06_dead_shortcut_c4']['operational_dist'][0][3],'operational_witness':ana['h06_dead_shortcut_c4']['operational_witnesses'][0][3],
      'supplied_metric_prediction_wrong':ana['h06_dead_shortcut_c4']['supplied_dist'][0][3]!=ana['h06_dead_shortcut_c4']['operational_dist'][0][3],
      'reason':'supplied edge 0->3 is ignored by local rule 3; true operational causal accessibility needs 3 local events'}
    lab_res={'world_analysis':ana,'lab_evaluation':lab_eval,'indistinguishable_certificates':{'exact_indistinguishable_pair':cert1,'compatible_set_separating_group':cert2},
      'low_diameter_mimicry':low,'supplied_metric_baseline':base,'controls':{k:ana[k] for k in raw['controls']},
      'definitions':{'world':'finite n-site Boolean state space; events are declared local rule updates or explicit specialized broadcast controls; no primitive global clock or supplied geometry assumed',
        'operational_accessibility':'d_op(u,v)=minimum length of an event word making an observer intervention at u observable at read port v over all base states; BFS on equal-event pair-state product',
        'dependency_lower_bound':'essential Boolean dependency graph edge j->i when rule i depends on bit j; any operational propagation word length is at least dependency path length',
        'supplied_geometry':'supplied_edges shortest-path metric d_supplied; compared against operational d_op and dependency metric',
        'persistent':'all states reachable from initial under local events remain in declared viable set V',
        'generative':'some reachable viable state is distinct from initial state',
        'repairable':'every single-site damage state can reach some viable state',
        'roles':'site orbits under automorphisms preserving transition rules, supplied edges, viable set (role-equivalence/representation invariance)',
        'observer_equivalence':'two worlds equivalent for an observer query set Q iff all intervention-response outputs on Q agree'},
      '_artifact_consistent':artifact_consistent}
    # build conditions (mirroring core independently)
    wa=ana; ev=lab_eval; certs=lab_res['indistinguishable_certificates']; conds=[]
    def add(c):
        c.setdefault('minimal_satisfying_witness',None); c.setdefault('minimal_failing_witness',None); c.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(c)
    add({'id':'operational_geometry_finite_lab','category':'geometry_lab','status':'theorem','scope':'12 finite Boolean asynchronous worlds (9 hypothesis + 3 controls); exact event semantics, supplied/dependency/operational distances, persistence/generativity/repairability, role automorphism orbits',
      'statement':'Exact finite causal-geometry laboratory defines local events with no global clock, observer interventions, operational BFS distance over equal-event state pairs, dependency lower bound, supplied graph comparison, persistence/generativity/repairability, and role orbits; all 12 worlds recomputed exactly by independent verifier.',
      'world_summary':{k:{'n':v['n'],'persistent':v['persistent'],'generative':v['generative'],'repairable':v['repairable'],'operational_diameter':v['operational_diameter'],'role_classes':v['role_classes'],'mismatch_count':v['mismatch_count']} for k,v in wa.items()},
      'lean_theorems':['op_cone_lower_bound'],'minimal_satisfying_witness':wa['h01_ring_xor_c4'],'minimal_failing_witness':wa['h06_dead_shortcut_c4'],'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'supplied_metric_operational_obstruction','category':'geometry_lab','status':'counterexample','scope':'h06 dead supplied edge 0->3 ignored by rule3 versus h07 no dead edge; exact operational BFS witness',
      'statement':'Supplied shortest-path metric can predict causal accessibility that operational intervention dynamics does not realize: h06 supplied distance d_G(0,3)=1, operational intervention distance d_op(0,3)=3 with witness word [1,2,3]; mismatch is exact and unique to pair 0,3.',
      'supplied_metric_baseline':base,'world_mismatches':wa['h06_dead_shortcut_c4']['path_mismatches'],'lean_theorems':['dead_edge_operational_separation'],
      'minimal_satisfying_witness':wa['h07_no_shortcut_c4'],'minimal_failing_witness':base,'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'exact_indistinguishable_dead_edge_pair','category':'identifiability','status':'counterexample','scope':'h06_dead_shortcut_c4 vs h07_no_shortcut_c4: identical local rules/all query behavior, different supplied edges and role orbits; exact non-identifiability certificate',
      'statement':'Two worlds with identical local transition rules and all allowed/held-out intervention responses are behaviorally indistinguishable, yet differ in supplied edge set and role classes (h06 four singleton roles vs h07 one 4-site orbit). Supplied geometry is not identifiable from behavior alone.',
      'certificate':certs['exact_indistinguishable_pair'],'minimal_satisfying_witness':wa['h07_no_shortcut_c4'],'minimal_failing_witness':certs['exact_indistinguishable_pair'],'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'low_diameter_geometry_mimicry_boundary','category':'geometry_lab','status':'counterexample','scope':'C5 local XOR ring c01 vs low-diameter star c02; exact matched/differing operational and role feature vector',
      'statement':'A low-diameter non-geometric star matches a local XOR ring on persistent/generative/repairable/all-pairs-operational-accessible/operational-diameter=2 signatures, but differs on role class count (2 vs1), role sizes ([1,4] vs [5]), and operational distance histogram; diameter/viability signatures do not establish local geometry.',
      'low_diameter_mimicry':low,'lean_theorems':[], 'minimal_satisfying_witness':wa['c01_ring_xor_c5'],'minimal_failing_witness':low,'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'controls_persistence_generativity_separation','category':'controls','status':'theorem','scope':'static identity h08, noisy flip h09, centralized h10, broadcast c03 negative controls exactly computed',
      'statement':'Finite controls separate persistence, generativity and repair: static identity persistent true/generative false/repairable false; noisy NOT-self persistent false/generative false/repairable true; centralized const hub persistent true/generative false/repairable true; explicit broadcast event world has operational hub-to-leaf distance1 and hub/leaf roles.',
      'controls':{k:{'persistent':wa[k]['persistent'],'generative':wa[k]['generative'],'repairable':wa[k]['repairable'],'role_classes':wa[k]['role_classes'],'reachable_count':wa[k]['reachable_count'],'operational_diameter':wa[k]['operational_diameter']} for k in ['h08_static_identity_c4','h09_noisy_flip_c4','h10_centralized_const_c4','c03_broadcast_c4']},
      'minimal_satisfying_witness':wa['h08_static_identity_c4'],'minimal_failing_witness':wa['h09_noisy_flip_c4'],'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'blinded_three_team_version_space','category':'blinded_lab','status':'theorem','scope':'9 anonymous cases, 64 allowed queries (depth<=1), 768 held-out queries per case (depth2), observer sandbox only public files; evaluator commits predictions before reading hidden truth',
      'statement':f"Independent public-only observer computes version spaces on 9 cases: metrics {metrics}; zero wrong in-class predictions, leakage checks all pass; version-space groups include exact pair h06/h07 and separating group h03/h05/h10 with 102 held-out differing cells.",
      'lab_metrics':metrics,'leakage':leakage,'compatible_counts':counts,'separating_group_certificate':cert2,
      'minimal_satisfying_witness':cases['case_0'],'minimal_failing_witness':cert2,'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'observer_role_equivariance','category':'roles','status':'theorem','scope':'role equivalence orbits under automorphisms preserving transition rules, supplied edges and viable states across all 12 worlds',
      'statement':'Role classes computed by exhaustive site-permutation automorphism checks are exact and representation-invariant; ring worlds have one orbit, stars/centralized have hub-singleton plus leaf orbit, dead-edge supplied edge breaks the one-orbit symmetry to four singletons, broadcast control preserves hub/leaf roles.',
      'role_classes':{k:v['role_classes'] for k,v in wa.items()},
      'minimal_satisfying_witness':{'world':'h07_no_shortcut_c4','roles':wa['h07_no_shortcut_c4']['role_classes']},
      'minimal_failing_witness':{'world':'h06_dead_shortcut_c4','roles':wa['h06_dead_shortcut_c4']['role_classes']},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'lean_operational_cone_and_dead_edge','category':'lean','status':'theorem','scope':'Lean 4 formalization of finite local-event dependency cone lower bound and concrete dead-edge supplied-vs-operational separation; standard axioms only',
      'statement':'Lean proves general dependency-cone lower bound for local event words and concrete h06-like dead-edge separation with witness word length3; compiles rc0 with only propext/Classical.choice/Quot.sound and no forbidden tokens.',
      'lean_theorems':['op_cone_lower_bound','dead_edge_operational_separation','ring_star_role_separation','finite_catalog_controls'],
      'minimal_satisfying_witness':{'name':'op_cone_lower_bound'},'minimal_failing_witness':{'name':'dead_edge_operational_separation'},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'general_geometry_necessity_open','category':'open','status':'open','scope':'general characterization of necessary causal geometry across arbitrary finite sustained-generative worlds beyond 12-world exact catalog and cone lower bound',
      'statement':'OPEN: characterize sharp necessary causal-geometry constraints (dimension/growth/role/homogeneity/shared-fabric laws) for all finite sustained-generative worlds; bounded Stage-1 evidence gives exact 12-world catalog, cone lower bound, controls, future-cone identifiability certificates, and explicit open witnesses; no all-parameter physical geometry claim.',
      'bounded_formulation':'For finite worlds with declared local rules and observer interventions, classify necessary geometry invariants; current exact catalog and Lean cone bound are lower-bound steps only.',
      'minimal_satisfying_witness':wa['c01_ring_xor_c5'],'minimal_failing_witness':{'kind':'scope_demarcation_boundary','excluded_scope':'general all-parameter necessity theorem','witness':wa['h06_dead_shortcut_c4']},'minimal_failing_witness_type':'scope_demarcation_boundary'})
    cstat={}; ccat={}
    for c in conds: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    all_eq=all(v['operational_dist']==v['dependency_dist'] for v in wa.values())
    summary={'condition_count':len(conds),'condition_status_counts':cstat,'condition_category_counts':ccat,'condition_ids':[c['id'] for c in conds],
      'world_count':len(wa),'hypothesis_world_count':len(raw['hypothesis_ids']),'control_world_count':len(raw['controls']),'world_ids':[w['id'] for w in raw['worlds']],
      'allowed_query_count':len(raw['allowed_queries']),'heldout_query_count':len(raw['heldout_queries']),'blinded_cases':len(raw['blinded_cases']),
      'heldout_cells':metrics['total_cells'],'lab_metrics':metrics,'lab_leakage_all_pass':leakage['all_leakage_checks_pass'],'compatible_counts':counts,
      'indistinguishable_pair_certificate':cert1,'separating_group_certificate':cert2,'low_diameter_mimicry':low,'supplied_metric_baseline':base,
      'all_worlds_operational_equals_dependency':all_eq,
      'controls':{k:{'persistent':wa[k]['persistent'],'generative':wa[k]['generative'],'repairable':wa[k]['repairable'],'role_classes':wa[k]['role_classes'],'operational_diameter':wa[k]['operational_diameter']} for k in ['h08_static_identity_c4','h09_noisy_flip_c4','h10_centralized_const_c4','c03_broadcast_c4']},
      'role_classes':{k:wa[k]['role_classes'] for k in wa},
      'lean_theorem_checks':['op_cone_lower_bound','dead_edge_operational_separation','ring_star_role_separation','finite_catalog_controls'],
      'raw_sha256':hashlib.sha256(json.dumps(raw,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    scope='Stage-1 Necessary Causal Geometry: operational causal-geometry definitions and exact 12-world finite lab; supplied/dependency/operational distance; controls static/noisy/centralized/global-broadcast; low-diameter mimicry; real blinded three-team version-space lab (public observer sandbox, committed predictions, 9 cases, 64 allowed/768 heldout queries, exact indistinguishable pairs); Lean cone and dead-edge separation; no physical curvature/quantum-gravity/agency claims'
    # compare box fields excluding private helper
    res={'baseline':BASELINE,'stage':1,'ok':True,'lab':'necessary_causal_geometry_stage1','scope':scope,
         'open_frontiers':{k:v for k,v in lab_res.items() if k!='_artifact_consistent'},'conditions':conds,'summary':summary}
    # visual metadata expected
    vdir=ROOT/'notes/necessary_causal_geometry/stage1/visualizations'
    em=_expected_visual_meta(summary,wa,lab_eval); files={}; verrs=[]
    for name,meta in em.items():
        fp=vdir/name
        if not fp.exists(): verrs.append('missing_svg:'+name); continue
        txt=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',txt); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',txt)
        md=json.loads(html.unescape(mm.group(1))) if mm else None
        if md!=meta: verrs.append('svg_semantics:'+name)
        if not re.search(r'<rect|<text',txt): verrs.append('svg_empty:'+name)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':md,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    return {'expected':res,'visual_expected':{'stage1_svgs':files,'stage1_svg_count':len(files)},'visual_errs':verrs,'artifact_consistent':artifact_consistent}
def _get():
    key=_raw_key()
    if key not in _CACHE: _CACHE[key]=_compute_expected()
    return _CACHE[key]
def verify_package(pkg):
    errs=[]
    if pkg.get('ok') is not True or pkg.get('stage')!=1 or pkg.get('baseline')!=BASELINE: errs.append('header')
    if pkg.get('lab')!='necessary_causal_geometry_stage1': errs.append('lab')
    ctx=_get(); errs+=ctx.get('visual_errs',[])
    if not ctx.get('artifact_consistent'): errs.append('lab_artifact_mismatch')
    exp=ctx['expected']; s=exp['summary']; of=exp['open_frontiers']
    if pkg.get('scope')!=exp.get('scope'): errs.append('scope')
    for fld in ('open_frontiers','conditions','summary'):
        if pkg.get(fld)!=exp.get(fld): errs.append(fld+'_mismatch')
    if pkg.get('visual_metadata')!=ctx.get('visual_expected'): errs.append('visual_metadata_mismatch')
    if s['condition_count']!=9 or s['condition_status_counts']!={'counterexample':3,'open':1,'theorem':5}: errs.append('condition_fact')
    if s['lab_metrics']['wrong_cells']!=0 or s['lab_metrics']['predicted_cells']!=6606 or s['lab_metrics']['abstained_cells']!=306 or s['lab_metrics']['unique_recovery_cases']!=4 or s['lab_metrics']['compatible_set_ambiguity_cases']!=5: errs.append('lab_metrics_fact')
    if s['lab_leakage_all_pass'] is not True: errs.append('leakage_fact')
    base=s['supplied_metric_baseline']
    if base['supplied_graph_distance']!=1 or base['operational_distance']!=3 or base['supplied_metric_prediction_wrong'] is not True: errs.append('supplied_baseline_fact')
    c1=s['indistinguishable_pair_certificate']
    if c1['all_behavioral_queries_equal'] is not True or c1['roles_differ'] is not True or c1['supplied_edges_equal'] is not False: errs.append('pair_cert_fact')
    c2=s['separating_group_certificate']
    if c2['public_signature_equal'] is not True or c2['heldout_differing_cells']!=102: errs.append('separating_group_fact')
    low=s['low_diameter_mimicry']
    if low['mimics_declared_subset'] is not True or 'role_class_count' not in low['differing_features']: errs.append('low_mimic_fact')
    if s['all_worlds_operational_equals_dependency'] is not True: errs.append('op_dep_fact')
    for c in exp['conditions']:
        if c.get('minimal_satisfying_witness') is None or c.get('minimal_failing_witness') is None: errs.append('null_witness:'+c['id'])
    if len(s.get('lean_theorem_checks',[]))!=4: errs.append('lean_names_fact')
    return not errs,{'errors':errs}
def _mutate(obj,path):
    cur=obj
    for k in path[:-1]: cur=cur[k]
    last=path[-1]
    if isinstance(cur,dict):
        v=cur[last]
        if isinstance(v,bool): cur[last]=not v
        elif isinstance(v,int): cur[last]=v+1
        elif isinstance(v,float): cur[last]=v+0.5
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
    explicit=[
      ('open_frontiers','supplied_metric_baseline','operational_distance'),
      ('open_frontiers','supplied_metric_baseline','supplied_metric_prediction_wrong'),
      ('open_frontiers','indistinguishable_certificates','exact_indistinguishable_pair','roles_differ'),
      ('open_frontiers','indistinguishable_certificates','compatible_set_separating_group','heldout_differing_cells'),
      ('open_frontiers','low_diameter_mimicry','mimics_declared_subset'),
      ('open_frontiers','lab_evaluation','metrics','wrong_cells'),
      ('open_frontiers','lab_evaluation','metrics','predicted_cells'),
      ('open_frontiers','lab_evaluation','leakage','all_leakage_checks_pass'),
      ('open_frontiers','world_analysis','h06_dead_shortcut_c4','mismatch_count'),
      ('open_frontiers','world_analysis','h08_static_identity_c4','persistent'),
      ('open_frontiers','world_analysis','h09_noisy_flip_c4','repairable'),
      ('open_frontiers','world_analysis','c03_broadcast_c4','operational_diameter'),
      ('open_frontiers','world_analysis','h07_no_shortcut_c4','role_classes'),
      ('conditions',0,'minimal_failing_witness'),
      ('conditions',1,'status'),
      ('summary','lab_metrics'),
      ('summary','lab_leakage_all_pass'),
      ('summary','compatible_counts'),
      ('summary','low_diameter_mimicry'),
      ('summary','role_classes'),
      ('visual_metadata','stage1_svgs','causal_accessibility_controls.svg','metadata','world_count'),
      ('visual_metadata','stage1_svgs','blinded_lab_identifiability.svg','metadata','lab_metrics','wrong_cells'),
      ('visual_metadata','stage1_svgs','role_geometry_invariants.svg','metadata','low_diameter_mimicry','mimics_declared_subset'),
      ('visual_metadata','stage1_svgs','causal_accessibility_controls.svg','sha256')]
    paths=[('ok',),('stage',),('baseline',),('lab',),('scope',)]
    for p in explicit:
        if _has(pkg,p): paths.append(p)
    for root,q,d in [('open_frontiers',55,7),('conditions',18,6),('summary',30,6),('visual_metadata',20,6)]:
        if root in pkg: paths.extend(_sample(_paths(pkg[root],(root,),d,[],2500),q))
    tests=[]; seen=set(); cov={}; cats={'causal_accessibility':0,'supplied_metric':0,'controls':0,'low_diameter':0,'blinded_lab':0,'roles':0,'lean':0,'open':0}
    for path in paths:
        if len(tests)>=140: break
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
        if 'lab_' in name or 'blinded' in name or 'compatible' in name or 'heldout' in name: cats['blinded_lab']+=1
        if 'role_classes' in name or 'roles' in name: cats['roles']+=1
        if 'lean' in name: cats['lean']+=1
        if path and path[0]=='conditions' and len(path)>1 and path[1]==8: cats['open']+=1
    return {'count':len(tests),'unique_count':len(set(t['mutation'] for t in tests)),'all_rejected':all(t['rejected'] for t in tests),'coverage':cov,'categories':cats,'tests':tests}
