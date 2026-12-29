"""Independent Stage-2 verifier."""
from __future__ import annotations
from itertools import product, permutations
from pathlib import Path
import copy,json,re,hashlib
BASELINE='ee622236'
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
# independent rule table: rows indexed [self*2+parity] for (s,p)=(0,0),(0,1),(1,0),(1,1)
RULES=[[0,0,0,0],[1,1,1,1],[0,0,1,1],[1,1,0,0],[0,1,0,1],[0,1,1,0],[0,0,0,1],[0,1,1,1]]
def nbs(k,topo,i):
    if topo=='ring':
        if k==2: return [1-i]
        return sorted({(i-1)%k,(i+1)%k}-{i})
    return [j for j in range(k) if j!=i]
def autos(k,topo):
    base=[nbs(k,topo,i) for i in range(k)]; out=[]
    for p in permutations(range(k)):
        if all(sorted(p[j] for j in base[i])==base[p[i]] for i in range(k)): out.append(p)
    return out
def makeF(k,topo,rules):
    N=1<<k; F=[0]*N; nb=[nbs(k,topo,i) for i in range(k)]
    for s in range(N):
        ns=0
        for i in range(k):
            par=0
            for j in nb[i]: par^=(s>>j)&1
            idx=((s>>i)&1)*2+par
            if RULES[rules[i]][idx]: ns|=1<<i
        F[s]=ns
    return F
def cyc(F):
    N=len(F); seen=set(); out=[]
    for s in range(N):
        if s in seen: continue
        p=[]; pos={}; x=s
        while x not in pos and x not in seen: pos[x]=len(p); p.append(x); x=F[x]
        if x in pos:
            c=p[pos[x]:]; mn=min(range(len(c)),key=lambda i:c[i:]+c[:i]); out.append(c[mn:]+c[:mn])
        seen.update(p)
    return out
def reachV(F,V,x):
    if x in V: return True
    for _ in range(len(F)):
        x=F[x]
        if x in V: return True
    return False
def class_world(k,topo,rules):
    F=makeF(k,topo,rules); V=set(range(1,(1<<k)-1)); fixed=[s for s in range(1<<k) if F[s]==s]
    cs=cyc(F)
    closed=all(F[s] in V for s in V)
    static=any(s in V for s in fixed)
    periodic=any(len(c)>=2 and all(s in V for s in c) for c in cs)
    repair=all(reachV(F,V,s^(1<<i)) for s in V for i in range(k))
    gen=False
    for seed in V:
        x=F[seed]; seen=set()
        for step in range(1,len(F)+1):
            if x in seen: break
            seen.add(x)
            if x in V and x!=seed and F[x]==x and all(reachV(F,V,x^(1<<i)) for i in range(k)):
                gen=True; break
            x=F[x]
        if gen: break
    # automorphisms preserving F
    aa=[]
    for p in autos(k,topo):
        ok=True
        for s in range(len(F)):
            ps=0
            for i in range(k):
                if (s>>i)&1: ps|=1<<p[i]
            fs=F[s]; fps=0
            for i in range(k):
                if (fs>>i)&1: fps|=1<<p[i]
            if F[ps]!=fps: ok=False; break
        if ok: aa.append(p)
    return {'F':F,'props':[closed,static,periodic,repair,gen,len(aa)>1],'autos':aa}
def recompute_family():
    worlds=[]; orbits={}
    for k in (2,3,4):
        for topo in ('ring','complete'):
            aa=autos(k,topo)
            for rules in product(range(8),repeat=k):
                c=class_world(k,topo,rules); F=c['F']; N=1<<k
                canon=None
                for p in aa:
                    G=[0]*N
                    for s in range(N):
                        ps=0
                        for i in range(k):
                            if (s>>i)&1: ps|=1<<p[i]
                        fs=F[s]; fps=0
                        for i in range(k):
                            if (fs>>i)&1: fps|=1<<p[i]
                        G[ps]=fps
                    t=tuple(G)
                    if canon is None or t<canon: canon=t
                key=(k,topo,canon); orbits.setdefault(key,[]).append(tuple(c['props']))
                worlds.append((k,topo,rules,dict(zip(PROPS,c['props']))))
    inv=all(len(set(v))==1 for v in orbits.values())
    counts={p:sum(1 for w in worlds if w[3][p]) for p in PROPS}
    return worlds,orbits,inv,counts
def selfmaint(delta):
    n=len(delta); adj=[set() for _ in range(n)]
    for u in range(n):
        for a in range(2): adj[u].add(delta[u][a])
    reach=[]
    for s0 in range(n):
        seen={s0}; st=[s0]
        while st:
            u=st.pop()
            for v in adj[u]:
                if v not in seen: seen.add(v); st.append(v)
        reach.append(seen)
    comps=[]; used=set()
    for u in range(n):
        if u in used: continue
        C={v for v in range(n) if v in reach[u] and u in reach[v]}; used|=C; comps.append(C)
    term=[C for C in comps if set().union(*(adj[u] for u in C)) <= C]
    return len(term)==1
def verify_package(pkg):
    errs=[]; s=pkg.get('summary',{})
    if pkg.get('ok') is not True or pkg.get('stage')!=2 or pkg.get('baseline')!=BASELINE: errs.append('header')
    worlds,orbits,inv,counts=recompute_family()
    if len(worlds)!=9344 or len(orbits)!=1308 or inv is not True: errs.append('family_recompute')
    if s.get('family_instances')!=9344 or s.get('orbit_classes')!=1308 or s.get('encoding_invariant')!=inv: errs.append('family_summary')
    for p in PROPS:
        if counts[p]!=s.get(p): errs.append('prop_count:'+p)
        if pkg.get('family',{}).get('property_counts',{}).get(p)!=counts[p]: errs.append('family_prop:'+p)
        th=pkg.get('family',{}).get('resource_thresholds',{}).get(p,{})
        # min resource values recompute
        ws=[w for w in worlds if w[3][p]]
        def rt(w):
            k,topo,_,_=w; deg=len(nbs(k,topo,0))
            return {'components':k,'memory_bits':k,'communication_degree':deg,'shared_organization':1 if topo=='complete' else 0}
        for dim in ('components','memory_bits','communication_degree','shared_organization'):
            mv=min(rt(w)[dim] for w in ws)
            if th.get(dim)!=mv: errs.append('threshold:%s:%s'%(p,dim))
    if sum(1 for p in PROPS if pkg.get('family',{}).get('necessity_failures',{}).get(p,{}).get('not_equivalent_to_resource_level'))!=6: errs.append('necessity_failures')
    if pkg.get('family',{}).get('controls',{}).get('centralized_control',{}).get('all_damaged_states_to_V') is not True: errs.append('central_control')
    # adaptive lab
    base=Path(__file__).resolve().parent/'data'
    try:
        pub=json.loads((base/'adaptive_public.json').read_text()); hid=json.loads((base/'private/adaptive_hidden.json').read_text())
        pas=json.loads((base/'adaptive_passive_eval.json').read_text()); act=json.loads((base/'adaptive_active_eval.json').read_text())
        adv=json.loads((base/'adaptive_adv_eval.json').read_text()); man=json.loads((base/'adaptive_manifest.json').read_text())
    except Exception as e: return False,{'errors':['adaptive_load:'+str(e)]}
    if len(pub['cases'])!=18: errs.append('adaptive_cases')
    for rec in pub['cases']:
        if set(rec.keys())!={'case_id','max_initial_depth','queries','initial_traces'}: errs.append('public_schema')
        if not re.fullmatch(r'aworld_\d{2}',rec.get('case_id','')): errs.append('public_id')
        if rec.get('max_initial_depth')!=2 or len(rec.get('queries',[]))!=16: errs.append('public_shape')
        if set(rec.get('initial_traces',{}).keys()) != {''.join(map(str,w)) for L in range(3) for w in product((0,1),repeat=L)}: errs.append('initial_trace_depth')
        for q in rec['queries']:
            if len(q)!=4 or any(ch not in '01' for ch in q): errs.append('query_shape')
    # verify hidden full traces consistent with delta/out
    for cid,h in hid['cases'].items():
        n=h['n_states']; delta=h['delta']; out=h['output']
        for w,seq in h['full_traces_up_to_4'].items():
            st=0; got=[str(out[st])]
            for ch in w: st=delta[st][int(ch)]; got.append(str(out[st]))
            if ''.join(got)!=seq: errs.append('hidden_trace:'+cid)
        if h['hidden_repair_class']!=('self-maintaining' if selfmaint(delta) else 'not-self-maintaining'): errs.append('hidden_class:'+cid)
    # evaluation checks and mirror
    if pas['summary']['unique_recovery_cases']!=9 or pas['summary']['compatible_set_ambiguity_cases']!=9 or pas['summary']['abstention_cases']!=0: errs.append('passive_metrics')
    if pas['summary']['cell_unique']!=199 or pas['summary']['cell_compatible_set']!=89 or pas['summary']['in_class_wrong_cells']!=0: errs.append('passive_cells')
    if act['summary']['unique_recovery_cases']!=18 or act['summary']['compatible_set_ambiguity_cases']!=0 or act['summary']['abstention_cases']!=0: errs.append('active_metrics')
    if act['summary']['cell_unique']!=288 or act['summary']['cell_compatible_set']!=0 or act['summary']['in_class_wrong_cells']!=0: errs.append('active_cells')
    if act['summary']['total_queries_used']!=24: errs.append('active_queries')
    if not (act['summary']['unique_recovery_cases']>pas['summary']['unique_recovery_cases'] and act['summary']['cell_compatible_set']<pas['summary']['cell_compatible_set']): errs.append('active_reduces_ambiguity')
    for cid,row in act['cases'].items():
        if not isinstance(row.get('compatible_models'),int) or row.get('compatible_models')<0: errs.append('compatible_model_count')
        if len(row.get('queries_used',[]))>3: errs.append('query_budget')
    # mirror summary fields
    mir={'passive_unique_cases':pas['summary']['unique_recovery_cases'],'passive_ambiguous_cases':pas['summary']['compatible_set_ambiguity_cases'],
         'passive_abstention_cases':pas['summary']['abstention_cases'],'passive_cell_unique':pas['summary']['cell_unique'],'passive_cell_compatible':pas['summary']['cell_compatible_set'],
         'active_unique_cases':act['summary']['unique_recovery_cases'],'active_ambiguous_cases':act['summary']['compatible_set_ambiguity_cases'],'active_abstention_cases':act['summary']['abstention_cases'],
         'active_cell_unique':act['summary']['cell_unique'],'active_cell_compatible':act['summary']['cell_compatible_set'],'active_queries_used':act['summary']['total_queries_used']}
    for k,v in mir.items():
        if s.get(k)!=v: errs.append('mirror:'+k)
    if s.get('active_in_class_wrong')!=0 or s.get('passive_in_class_wrong')!=0: errs.append('wrong_in_class')
    # adversary pair recompute
    if adv.get('cases')!=12: errs.append('adv_cases')
    if adv['modes']['active']['evaluation']['summary']['in_class_wrong_cells']!=0: errs.append('adv_in_class_wrong')
    apub=json.loads((base/'adaptive_adv_public.json').read_text()); ah=json.loads((base/'adaptive_adv_hidden.json').read_text())
    pa=next(c for c in apub['cases'] if c['case_id']=='pair45_a'); pb=next(c for c in apub['cases'] if c['case_id']=='pair45_b')
    ha=ah['cases']['pair45_a']; hb=ah['cases']['pair45_b']
    same_reach=all(ha['delta'][s]==hb['delta'][s] and ha['output'][s]==hb['output'][s] for s in range(4))
    # reachable states of b
    seen={0}; st=[0]
    while st:
        u=st.pop()
        for a in range(2):
            v=hb['delta'][u][a]
            if v not in seen: seen.add(v); st.append(v)
    unreach=sorted(set(range(5))-seen)
    same_traces=(pa['initial_traces']==pb['initial_traces'] and ha['full_traces_up_to_4']==hb['full_traces_up_to_4'])
    cdiff=ha['hidden_repair_class']!=hb['hidden_repair_class']
    pc=adv['pair_certificates']['pair45']
    if not (same_reach and unreach==[4] and same_traces and cdiff and pc.get('no_bounded_query_resolves_class') is True and pc.get('different_hidden_classes') is True): errs.append('pair45')
    if not (pc.get('same_behavior_on_reachable') is True and pc.get('same_full_traces_up_to_4') is True and pc.get('unreachable_states_b')==[4]): errs.append('pair45_fields')
    if man.get('observer_static_audits',{}).get('adaptive_observer.py',{}).get('no_secret_access') is not True or man.get('observer_static_audits',{}).get('adaptive_observer.py',{}).get('no_local_imports') is not True: errs.append('observer_audit')
    if s.get('adversarial_cases')!=12 or s.get('pair45_no_bounded_query') is not True or s.get('pair45_classes_different') is not True: errs.append('summary_adv')
    if s.get('min_components_all_props')!=2 or s.get('min_memory_bits_all_props')!=2 or s.get('min_comm_degree_all_props')!=1 or s.get('min_shared_all_props')!=0: errs.append('summary_thresholds')
    if s.get('necessity_failure_properties')!=sum(1 for p in PROPS if pkg.get('family',{}).get('necessity_failures',{}).get(p,{}).get('not_equivalent_to_resource_level')): errs.append('summary_necessity_failures')
    # package adaptive blocks must match independently loaded files
    lab=pkg.get('adaptive_lab',{})
    if lab.get('passive',{}).get('summary')!=pas['summary']: errs.append('pkg_passive')
    if lab.get('active',{}).get('summary')!=act['summary']: errs.append('pkg_active')
    if lab.get('adversarial',{}).get('pair_certificates')!=adv.get('pair_certificates'): errs.append('pkg_adv_pairs')
    return not errs,{'errors':errs}
def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'errors':info.get('errors',[])[:2]})
    add('header',lambda p:p.__setitem__('ok',False)); add('baseline',lambda p:p.__setitem__('baseline','x'))
    add('instances',lambda p:p['summary'].__setitem__('family_instances',0))
    add('orbits',lambda p:p['summary'].__setitem__('orbit_classes',0))
    add('invariant',lambda p:p['summary'].__setitem__('encoding_invariant',False))
    add('prop_dist',lambda p:p['summary'].__setitem__('distinction_closed',0))
    add('prop_gen',lambda p:p['summary'].__setitem__('generative',0))
    add('prop_replace',lambda p:p['summary'].__setitem__('role_replaceability',0))
    add('threshold_comm',lambda p:p['summary'].__setitem__('min_comm_degree_all_props',0))
    add('threshold_shared',lambda p:p['summary'].__setitem__('min_shared_all_props',1))
    add('necessity_failures',lambda p:p['summary'].__setitem__('necessity_failure_properties',0))
    add('central',lambda p:p['family']['controls']['centralized_control'].__setitem__('all_damaged_states_to_V',False))
    add('passive_unique',lambda p:p['summary'].__setitem__('passive_unique_cases',0))
    add('passive_cells',lambda p:p['summary'].__setitem__('passive_cell_unique',0))
    add('active_unique',lambda p:p['summary'].__setitem__('active_unique_cases',0))
    add('active_compat',lambda p:p['summary'].__setitem__('active_cell_compatible',1))
    add('active_queries',lambda p:p['summary'].__setitem__('active_queries_used',0))
    add('active_wrong',lambda p:p['summary'].__setitem__('active_in_class_wrong',1))
    add('adv_cases',lambda p:p['summary'].__setitem__('adversarial_cases',0))
    add('pair_no_bound',lambda p:p['summary'].__setitem__('pair45_no_bounded_query',False))
    add('pair_class',lambda p:p['summary'].__setitem__('pair45_classes_different',False))
    add('adaptive_block',lambda p:p['adaptive_lab']['active']['summary'].__setitem__('unique_recovery_cases',0))
    add('adv_block',lambda p:p['adaptive_lab']['adversarial']['pair_certificates']['pair45'].__setitem__('no_bounded_query_resolves_class',False))
    return {'count':len(tests),'all_rejected':all(x['rejected'] for x in tests),'tests':tests}
