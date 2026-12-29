"""Independent verifier for Sustained Organization Stage 2 (causal-depth family + adaptive lab)."""
from __future__ import annotations
from itertools import product, permutations
from pathlib import Path
import copy,json,re,hashlib
BASELINE='ee622236'
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
# independent rule tables g(self,parity): order (0,0),(0,1),(1,0),(1,1)
RULES=[[0,0,0,0],[1,1,1,1],[0,0,1,1],[1,1,0,0],[0,1,0,1],[0,1,1,0],[0,0,0,1],[0,1,1,1]]
def _nb(k,topo,i):
    if topo=='ring':
        if k==2: return [1-i]
        return sorted({(i-1)%k,(i+1)%k}-{i})
    return [j for j in range(k) if j!=i]
def _autos(k,topo):
    base=[_nb(k,topo,i) for i in range(k)]; out=[]
    for p in permutations(range(k)):
        if all(sorted(p[j] for j in base[i])==base[p[i]] for i in range(k)): out.append(p)
    return out
def _micro(k,topo,rules):
    N=1<<k; F=[0]*N; nb=[_nb(k,topo,i) for i in range(k)]
    for s in range(N):
        ns=0
        for i in range(k):
            par=0
            for j in nb[i]: par^=(s>>j)&1
            if RULES[rules[i]][((s>>i)&1)*2+par]: ns|=1<<i
        F[s]=ns
    return F
def _map(k,topo,rules,depth):
    F=_micro(k,topo,rules)
    for _ in range(1,depth): F=[F[F[s]] for s in range(len(F))]
    return F
def _vset(k): return set(range(1,(1<<k)-1))
def _cycles(F):
    N=len(F); seen=set(); out=[]
    for s in range(N):
        if s in seen: continue
        p=[]; pos={}; x=s
        while x not in pos and x not in seen: pos[x]=len(p); p.append(x); x=F[x]
        if x in pos:
            c=p[pos[x]:]; mn=min(range(len(c)),key=lambda i:c[i:]+c[:i]); out.append(c[mn:]+c[:mn])
        seen.update(p)
    return out
def _reach(F,V,x):
    if x in V: return True
    for _ in range(len(F)):
        x=F[x]
        if x in V: return True
    return False
def _classify_F(F,k,topo):
    V=_vset(k); fixed=[s for s in range(len(F)) if F[s]==s]; cs=_cycles(F)
    closed=all(F[s] in V for s in V)
    static=any(s in V for s in fixed)
    periodic=any(len(c)>=2 and all(s in V for s in c) for c in cs)
    repair=all(_reach(F,V,s^(1<<i)) for s in V for i in range(k))
    gen=False
    for seed in V:
        seen=set(); x=F[seed]
        for step in range(1,len(F)+1):
            if x in seen: break
            seen.add(x)
            if x in V and x!=seed and F[x]==x and all(_reach(F,V,x^(1<<i)) for i in range(k)):
                gen=True; break
            x=F[x]
        if gen: break
    aa=[]
    for p in _autos(k,topo):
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
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repair,
            'generative':gen,'role_replaceability':len(aa)>1}
def _rt(k,topo,depth):
    return {'components':k,'memory_bits':k,'communication_degree':len(_nb(k,topo,0)),'causal_depth':depth,
            'shared_organization':1 if topo=='complete' else 0}
_FAM_CACHE={}
def _recompute():
    if 'res' in _FAM_CACHE: return _FAM_CACHE['res']
    worlds=[]; orbits={}
    for k in (2,3,4):
        for topo in ('ring','complete'):
            aa=_autos(k,topo)
            for depth in (1,2):
                for rules in product(range(8),repeat=k):
                    F=_map(k,topo,rules,depth); props=_classify_F(F,k,topo)
                    N=1<<k; canon=None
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
                    key=(k,topo,depth,canon); orbits.setdefault(key,[]).append(tuple(props[p] for p in PROPS))
                    worlds.append({'k':k,'topo':topo,'depth':depth,'rules':rules,'F':F,'props':props})
    inv=all(len(set(v))==1 for v in orbits.values())
    counts={p:sum(1 for w in worlds if w['props'][p]) for p in PROPS}
    class_counts={}
    for w in worlds:
        cid=f"{w['topo']}_k{w['k']}_d{w['depth']}"; class_counts[cid]=class_counts.get(cid,0)+1
    res=(worlds,orbits,inv,counts,class_counts); _FAM_CACHE['res']=res; return res
def _recompute_eval(pub,hid,preds,trans,mode,budget):
    cases={}; comp_counts={}; cell_u=cell_c=cell_a=wrong_cells=0
    ucases=acases=absx=wcases=inclass_wrong=0
    by_case={}
    for t in trans: by_case.setdefault(t['case_id'],[]).append(t['word'])
    for rec in pub['cases']:
        cid=rec['case_id']; truth=hid['cases'][cid]; pr=preds.get(cid,{})
        qp=pr.get('query_predictions',{}); comp_counts[cid]=pr.get('compatible_models')
        used=by_case.get(cid,[])
        if len(used)>budget or any(w not in {''.join(map(str,z)) for z in product((0,1),repeat=3)} for w in used) or any(w in rec['queries'] for w in used):
            raise ValueError('query_budget_or_overlap')
        if len(used)!=len(pr.get('queries_used',[])):
            raise ValueError('transcript_mismatch')
        u=c=a=w=0; failed=False
        for q in rec['queries']:
            v=qp.get(q,{'status':'abstain','values':[]}); st=v.get('status','abstain')
            if st=='unique':
                cell_u+=1
                if v.get('values',[None])[0]==truth['query_outputs'][q]: u+=1
                else: w+=1; failed=True
            elif st=='compatible_set':
                cell_c+=1
                if truth['query_outputs'][q] in v.get('values',[]): c+=1
                else: w+=1; failed=True
            else:
                cell_a+=1; a+=1
        wrong_cells+=w
        if failed:
            wcases+=1; status='wrong'
            if truth['n_states']<=3: inclass_wrong+=w
        elif a>0: absx+=1; status='abstention'
        elif c>0: acases+=1; status='compatible_set_ambiguity'
        else: ucases+=1; status='unique_recovery'
        cases[cid]={'status':status,'unique_cells':u,'compatible_cells':c,'abstain_cells':a,'wrong_cells':w,
                    'compatible_models':comp_counts[cid],'queries_used':pr.get('queries_used',[]),'in_class':truth['n_states']<=3}
    return {'mode':mode,'budget':budget,'cases':cases,'summary':{
      'total_cases':len(pub['cases']),'unique_recovery_cases':ucases,'compatible_set_ambiguity_cases':acases,
      'abstention_cases':absx,'wrong_cases':wcases,'in_class_wrong_cells':inclass_wrong,
      'cell_unique':cell_u,'cell_compatible_set':cell_c,'cell_abstain':cell_a,'wrong_cells':wrong_cells,
      'total_queries_used':len(trans),'compatible_model_counts':comp_counts}}
def _selfmaint(delta):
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
def _unreach(delta,start=0):
    seen={start}; st=[start]
    while st:
        u=st.pop()
        for a in range(2):
            v=delta[u][a]
            if v not in seen: seen.add(v); st.append(v)
    return sorted(set(range(len(delta)))-seen)
def verify_package(pkg):
    errs=[]; s=pkg.get('summary',{})
    if pkg.get('ok') is not True or pkg.get('stage')!=2 or pkg.get('baseline')!=BASELINE: errs.append('header')
    if not isinstance(pkg.get('scope'),str) or '18,688' not in pkg.get('scope',''): errs.append('scope')
    worlds,orbits,inv,counts,class_counts=_recompute()
    if len(worlds)!=18688 or len(orbits)!=2287 or inv is not True: errs.append('family_recompute')
    fam=pkg.get('family',{})
    if s.get('family_instances')!=18688 or s.get('orbit_classes')!=2287 or s.get('encoding_invariant')!=inv: errs.append('family_summary')
    if fam.get('worlds')!=18688 or fam.get('orbits')!=2287 or fam.get('encoding_invariant')!=inv: errs.append('family_block')
    if s.get('class_counts')!=class_counts or fam.get('class_counts')!=class_counts: errs.append('class_counts')
    for p in PROPS:
        if counts[p]!=s.get(p) or fam.get('property_counts',{}).get(p)!=counts[p]: errs.append('prop_count:'+p)
        ws=[w for w in worlds if w['props'][p]]
        th=fam.get('resource_thresholds',{}).get(p,{})
        for dim in ('components','memory_bits','communication_degree','causal_depth','shared_organization'):
            mv=min(_rt(w['k'],w['topo'],w['depth'])[dim] for w in ws)
            if th.get(dim)!=mv: errs.append('threshold:%s:%s'%(p,dim))
            bth=fam.get('boundary_table',{}).get(p,{}).get('thresholds',{}).get(dim,{})
            if bth.get('min_value')!=mv: errs.append('boundary_threshold:%s:%s'%(p,dim))
            wt=bth.get('witness')
            if not isinstance(wt,dict): errs.append('threshold_witness:'+p); continue
            wf=_map(wt['k'],wt['topology'],[int(x) for x in wt['rules']],wt['depth'])
            if not _classify_F(wf,wt['k'],wt['topology'])[p] or _rt(wt['k'],wt['topology'],wt['depth'])[dim]!=mv: errs.append('threshold_witness_bad:%s:%s'%(p,dim))
        # necessity failure witnesses / classification
        nf=fam.get('necessity_failures',{}).get(p,{})
        cls=fam.get('boundary_table',{}).get(p,{}).get('classification',{})
        for tag,expect in (('low_resource_satisfying',True),('high_resource_failing',False),('high_resource_satisfying',True)):
            w=nf.get(tag)
            if tag=='high_resource_satisfying' and w is None: continue
            if not isinstance(w,dict): errs.append('nf_missing:%s:%s'%(p,tag)); continue
            F=_map(w['k'],w['topology'],[int(x) for x in w['rules']],w['depth'])
            if _classify_F(F,w['k'],w['topology'])[p] is not expect: errs.append('nf_witness:%s:%s'%(p,tag))
        if cls.get('implementation_contingent') is not (nf.get('low_resource_satisfying') is not None and nf.get('high_resource_failing') is not None): errs.append('nf_class:'+p)
        if cls.get('resource_sufficient') is not (nf.get('high_resource_failing') is None): errs.append('nf_sufficient:'+p)
        if nf.get('not_equivalent_to_resource_level') is not cls.get('implementation_contingent'): errs.append('nf_flag:'+p)
    if s.get('necessity_failure_properties')!=sum(1 for p in PROPS if fam.get('necessity_failures',{}).get(p,{}).get('not_equivalent_to_resource_level')): errs.append('summary_nf')
    # controls recomputed from F
    ctr=fam.get('controls',{})
    for name in ('non_generative_identity','static_nonrepairable','noise_full_cycle'):
        c=ctr.get(name)
        if not isinstance(c,dict): errs.append('control_missing:'+name); continue
        F=[int(x) for x in c.get('F',[])]
        if len(F)!=4: errs.append('control_F:'+name); continue
        comp=_classify_F(F,2,'complete')
        for p in PROPS:
            if c.get(p)!=comp[p]: errs.append('control_prop:%s:%s'%(name,p))
    cen=ctr.get('centralized_control',{})
    if not (cen.get('components')==1 and cen.get('memory_bits')==2 and cen.get('communication_degree')==0 and cen.get('causal_depth')==1 and cen.get('shared_organization')==1): errs.append('central_resources')
    F=[int(x) for x in cen.get('F',[])]
    if len(F)!=4 or not all(F[s] in _vset(2) for s in range(4)) or cen.get('all_damaged_states_to_V') is not True: errs.append('central_repair')
    comp2=_classify_F(F,2,'complete')
    if cen.get('properties')!={p:comp2[p] for p in PROPS}: errs.append('central_props')
    # adaptive lab raw recomputation
    base=Path(__file__).resolve().parent/'data'
    try:
        pub=json.loads((base/'adaptive_public.json').read_text()); hid=json.loads((base/'private/adaptive_hidden.json').read_text())
        apub=json.loads((base/'adaptive_adv_public.json').read_text()); ah=json.loads((base/'adaptive_adv_hidden.json').read_text())
        man=json.loads((base/'adaptive_manifest.json').read_text())
    except Exception as e: return False,{'errors':['data_load:'+str(e)]}
    if len(pub['cases'])!=18: errs.append('adaptive_cases')
    for rec in pub['cases']:
        if set(rec.keys())!={'case_id','max_initial_depth','queries','initial_traces'}: errs.append('public_schema')
        if not re.fullmatch(r'aworld_\d{2}',rec.get('case_id','')): errs.append('public_id')
        if rec.get('max_initial_depth')!=2 or len(rec.get('queries',[]))!=16: errs.append('public_shape')
        exp_keys={''.join(map(str,w)) for L in range(3) for w in product((0,1),repeat=L)}
        if set(rec.get('initial_traces',{}).keys())!=exp_keys: errs.append('initial_trace_depth')
    # ensure no hidden data in adaptive_public
    for cid,h in hid['cases'].items():
        for w,seq in h['full_traces_up_to_4'].items():
            st=0; got=[str(h['output'][st])]
            for ch in w: st=h['delta'][st][int(ch)]; got.append(str(h['output'][st]))
            if ''.join(got)!=seq: errs.append('hidden_trace:'+cid)
        if h['hidden_repair_class']!=('self-maintaining' if _selfmaint(h['delta']) else 'not-self-maintaining'): errs.append('hidden_class:'+cid)
    rec_evals={}
    for mode,budget in (('passive',0),('active',3)):
        try:
            preds=json.loads((base/f'adaptive_{mode}_predictions.json').read_text())['predictions']
            trans=json.loads((base/f'adaptive_{mode}_transcript.json').read_text())['transcript']
            evfile=json.loads((base/f'adaptive_{mode}_eval.json').read_text())
        except Exception as e: errs.append('adaptive_file:'+mode); continue
        comp=_recompute_eval(pub,hid,preds,trans,mode,budget)
        rec_evals[mode]=comp
        if evfile!=comp: errs.append('eval_file_mismatch:'+mode)
        if pkg.get('adaptive_lab',{}).get(mode)!=comp: errs.append('pkg_eval_mismatch:'+mode)
        if man.get('evaluations',{}).get(mode,{}).get('summary')!=comp['summary']: errs.append('manifest_eval:'+mode)
        # hashes of raw files
        for fn,key in [(f'adaptive_{mode}_predictions.json','predictions'),(f'adaptive_{mode}_transcript.json','transcript')]:
            hp=man.get('adaptive_files',{}).get(fn)
            if hp!=hashlib.sha256((base/fn).read_bytes()).hexdigest(): errs.append('manifest_hash:'+fn)
    pas=rec_evals.get('passive'); act=rec_evals.get('active')
    if pas and act:
        if not (act['summary']['unique_recovery_cases']>pas['summary']['unique_recovery_cases'] and act['summary']['cell_compatible_set']<pas['summary']['cell_compatible_set']): errs.append('active_gain')
        if act['summary']['in_class_wrong_cells']!=0 or pas['summary']['in_class_wrong_cells']!=0: errs.append('adaptive_wrong')
        # summary mirror
        sm={'passive_unique_cases':pas['summary']['unique_recovery_cases'],'passive_ambiguous_cases':pas['summary']['compatible_set_ambiguity_cases'],'passive_abstention_cases':pas['summary']['abstention_cases'],'passive_cell_unique':pas['summary']['cell_unique'],'passive_cell_compatible':pas['summary']['cell_compatible_set'],'active_unique_cases':act['summary']['unique_recovery_cases'],'active_ambiguous_cases':act['summary']['compatible_set_ambiguity_cases'],'active_abstention_cases':act['summary']['abstention_cases'],'active_cell_unique':act['summary']['cell_unique'],'active_cell_compatible':act['summary']['cell_compatible_set'],'active_queries_used':act['summary']['total_queries_used']}
        for k,v in sm.items():
            if s.get(k)!=v: errs.append('summary:'+k)
        if s.get('passive_in_class_wrong')!=pas['summary']['in_class_wrong_cells']: errs.append('summary:passive_in_class_wrong')
        if s.get('active_in_class_wrong')!=act['summary']['in_class_wrong_cells']: errs.append('summary:active_in_class_wrong')
        if pkg.get('adaptive_lab',{}).get('manifest')!=man: errs.append('pkg_manifest')
    # adversarial raw recompute
    advfile=json.loads((base/'adaptive_adv_eval.json').read_text())
    if s.get('adversarial_active_in_class_wrong')!=advfile['modes']['active']['evaluation']['summary']['in_class_wrong_cells']: errs.append('summary:adv_in_class_wrong')
    if pkg.get('adaptive_lab',{}).get('adversarial',{}).get('pair_certificates')!=advfile.get('pair_certificates'): errs.append('pkg_adv_pairs')
    for mode,budget in (('passive',0),('active',3)):
        try:
            preds=json.loads((base/f'adaptive_adv_{mode}_predictions.json').read_text())['predictions']
            trans=json.loads((base/f'adaptive_adv_{mode}_transcript.json').read_text())['transcript']
        except Exception: errs.append('adv_raw:'+mode); continue
        comp=_recompute_eval(apub,ah,preds,trans,mode,budget)
        if comp!=advfile['modes'][mode]['evaluation']: errs.append('adv_eval_file:'+mode)
        if pkg.get('adaptive_lab',{}).get('adversarial',{}).get('modes',{}).get(mode,{}).get('evaluation')!=comp: errs.append('adv_pkg_eval:'+mode)
    # pair45 recompute
    pa=next(c for c in apub['cases'] if c['case_id']=='pair45_a'); pb=next(c for c in apub['cases'] if c['case_id']=='pair45_b')
    ha=ah['cases']['pair45_a']; hb=ah['cases']['pair45_b']
    same_reach=all(ha['delta'][s]==hb['delta'][s] and ha['output'][s]==hb['output'][s] for s in range(4))
    unreach=_unreach(hb['delta'],0)
    same_traces=(pa['initial_traces']==pb['initial_traces'] and ha['full_traces_up_to_4']==hb['full_traces_up_to_4'])
    cdiff=ha['hidden_repair_class']!=hb['hidden_repair_class']
    pc=advfile['pair_certificates']['pair45']
    if not (same_reach and unreach==[4] and same_traces and cdiff and pc.get('no_bounded_query_resolves_class') is True and pc.get('different_hidden_classes') is True): errs.append('pair45')
    if pc.get('same_behavior_on_reachable') is not True or pc.get('same_full_traces_up_to_4') is not True or pc.get('unreachable_states_b')!=[4]: errs.append('pair45_fields')
    if s.get('adversarial_cases')!=12 or s.get('pair45_no_bounded_query') is not True or s.get('pair45_classes_different') is not True: errs.append('adv_summary')
    if s.get('adversarial_active_in_class_wrong')!=0: errs.append('adv_inclass')
    if s.get('min_components_all_props')!=2 or s.get('min_memory_bits_all_props')!=2 or s.get('min_comm_degree_all_props')!=1 or s.get('min_causal_depth_all_props')!=1 or s.get('min_shared_all_props')!=0: errs.append('min_thresholds')
    if man.get('observer_static_audits',{}).get('adaptive_observer.py',{}).get('no_secret_access') is not True or man.get('observer_static_audits',{}).get('adaptive_observer.py',{}).get('no_local_imports') is not True: errs.append('observer_audit')
    return not errs,{'errors':errs}
def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'errors':info.get('errors',[])[:2]})
    add('header',lambda p:p.__setitem__('ok',False)); add('baseline',lambda p:p.__setitem__('baseline','x')); add('scope',lambda p:p.__setitem__('scope','nonsense'))
    add('instances',lambda p:p['summary'].__setitem__('family_instances',0)); add('orbits',lambda p:p['summary'].__setitem__('orbit_classes',0))
    add('invariant',lambda p:p['summary'].__setitem__('encoding_invariant',False))
    add('class_counts',lambda p:p['summary']['class_counts'].__setitem__('ring_k2_d1',0))
    add('prop_dist',lambda p:p['summary'].__setitem__('distinction_closed',0)); add('prop_gen',lambda p:p['summary'].__setitem__('generative',0))
    add('threshold_component',lambda p:p['summary'].__setitem__('min_components_all_props',0))
    add('threshold_depth',lambda p:p['summary'].__setitem__('min_causal_depth_all_props',2))
    add('nf_count',lambda p:p['summary'].__setitem__('necessity_failure_properties',0))
    add('boundary_min',lambda p:p['family']['boundary_table']['repairable']['thresholds']['communication_degree'].__setitem__('min_value',99))
    add('boundary_class',lambda p:p['family']['boundary_table']['repairable']['classification'].__setitem__('implementation_contingent',False))
    add('nf_witness',lambda p:p['family']['necessity_failures']['repairable']['low_resource_satisfying'].__setitem__('rules',[0]*2))
    add('nf_high_witness',lambda p:p['family']['necessity_failures']['repairable'].__setitem__('high_resource_failing',p['family']['necessity_failures']['repairable']['high_resource_satisfying']))
    add('control_F',lambda p:p['family']['controls']['non_generative_identity'].__setitem__('F',[1,1,1,1]))
    add('control_prop',lambda p:p['family']['controls']['noise_full_cycle'].__setitem__('repairable',not p['family']['controls']['noise_full_cycle']['repairable']))
    add('central_repair',lambda p:p['family']['controls']['centralized_control'].__setitem__('F',[0,1,2,3]))
    add('central_flag',lambda p:p['family']['controls']['centralized_control'].__setitem__('all_damaged_states_to_V',False))
    add('central_res',lambda p:p['family']['controls']['centralized_control'].__setitem__('communication_degree',1))
    add('passive_unique',lambda p:p['summary'].__setitem__('passive_unique_cases',0))
    add('passive_cells',lambda p:p['summary'].__setitem__('passive_cell_unique',0))
    add('active_unique',lambda p:p['summary'].__setitem__('active_unique_cases',0))
    add('active_compat',lambda p:p['summary'].__setitem__('active_cell_compatible',0))
    add('active_queries',lambda p:p['summary'].__setitem__('active_queries_used',0))
    add('active_wrong',lambda p:p['summary'].__setitem__('active_in_class_wrong',1))
    def mut_case(p):
        c=next(iter(p['adaptive_lab']['active']['cases'].values())); c['status']='wrong'; c['unique_cells']=0; c['wrong_cells']=16; c['compatible_models']=999999
    add('adaptive_per_case',mut_case)
    add('passive_eval_cell',lambda p:p['adaptive_lab']['passive']['summary'].__setitem__('cell_unique',0))
    add('adv_cases',lambda p:p['summary'].__setitem__('adversarial_cases',0))
    add('pair_no_bound',lambda p:p['summary'].__setitem__('pair45_no_bounded_query',False))
    add('pair_class',lambda p:p['summary'].__setitem__('pair45_classes_different',False))
    add('pair_block',lambda p:p['adaptive_lab']['adversarial']['pair_certificates']['pair45'].__setitem__('no_bounded_query_resolves_class',False))
    add('adv_eval_case',lambda p:next(iter(p['adaptive_lab']['adversarial']['modes']['active']['evaluation']['cases'].values())).__setitem__('status','wrong'))
    add('manifest_audit',lambda p:p['adaptive_lab']['manifest']['observer_static_audits']['adaptive_observer.py'].__setitem__('no_secret_access',False))
    return {'count':len(tests),'all_rejected':all(x['rejected'] for x in tests),'tests':tests}
