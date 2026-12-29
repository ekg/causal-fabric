"""Independent verifier for Sustained Organization Stage 3."""
from __future__ import annotations
from itertools import product
from pathlib import Path
import copy,json,hashlib,re,sys
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2 import verifier as v2
BASELINE='567f812e'
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
DIMS=['components','memory_bits','communication_degree','causal_depth','shared_organization']
def _class_arb(F,V,bits):
    V=set(V); N=len(F); cs=v2._cycles(F); fixed=[s for s in range(N) if F[s]==s]
    closed=all(F[s] in V for s in V); static=any(s in V for s in fixed)
    periodic=any(len(c)>=2 and all(s in V for s in c) for c in cs)
    repair=all(v2._reach(F,V,s^(1<<i)) for s in V for i in range(bits))
    gen=False
    for seed in V:
        seen=set(); x=F[seed]
        for _ in range(1,N+1):
            if x in seen: break
            seen.add(x)
            if x in V and x!=seed and F[x]==x and all(v2._reach(F,V,x^(1<<i)) for i in range(bits)): gen=True; break
            x=F[x]
        if gen: break
    return {'distinction_closed':closed,'static_viable':static,'periodic_viable':periodic,'repairable':repair,'generative':gen,'role_replaceability':False}
def _build_atlas():
    worlds,orbits,inv,counts,class_counts=v2._recompute(); extras=[]
    F=[1,1,1,1]; extras.append({'class':'centralized_1site_2bit','resource':{'components':1,'memory_bits':2,'communication_degree':0,'causal_depth':1,'shared_organization':1},'F':F,'props':_class_arb(F,{1,2},2),'witness':{'F':F,'rules':None,'class':'centralized_1site_2bit'}})
    F2=[1]*16; extras.append({'class':'centralized_1site_4bit','resource':{'components':1,'memory_bits':4,'communication_degree':0,'causal_depth':1,'shared_organization':1},'F':F2,'props':_class_arb(F2,list(range(1,15)),4),'witness':{'F':F2,'rules':None,'class':'centralized_1site_4bit'}})
    points={}
    for w in worlds:
        cid=f"{w['topo']}_k{w['k']}_d{w['depth']}"; r=v2._rt(w['k'],w['topo'],w['depth'])
        d=points.setdefault(cid,{'class':cid,'resource':r,'count':0,'props':{p:0 for p in PROPS},'witness_sat':{},'witness_fail':{}})
        d['count']+=1
        for p in PROPS:
            if w['props'][p]:
                d['props'][p]+=1
                if p not in d['witness_sat']: d['witness_sat'][p]={'class':cid,'rules':w['rules'],'k':w['k'],'topology':w['topo'],'depth':w['depth']}
            elif p not in d['witness_fail']: d['witness_fail'][p]={'class':cid,'rules':w['rules'],'k':w['k'],'topology':w['topo'],'depth':w['depth']}
    for ex in extras:
        cid=ex['class']; points[cid]={'class':cid,'resource':ex['resource'],'count':1,'props':{p:(1 if ex['props'][p] else 0) for p in PROPS},
            'witness_sat':{p:ex['witness'] for p in PROPS if ex['props'][p]},'witness_fail':{p:ex['witness'] for p in PROPS if not ex['props'][p]}}
    vec=lambda r:tuple(r[d] for d in DIMS)
    le=lambda r,s:all(a<=b for a,b in zip(r,s))
    dom=lambda r,s:le(r,s) and r!=s
    atlas={}
    for p in PROPS:
        sat=[cid for cid,d in points.items() if d['props'][p]>0]; frontier=[]; dominated={}
        for cid in sat:
            r=vec(points[cid]['resource']); ds=[oid for oid in sat if dom(vec(points[oid]['resource']),r)]
            if not ds: frontier.append(cid)
            else: dominated[cid]=sorted(ds)
        frontier=sorted(frontier,key=lambda c:vec(points[c]['resource'])); per={}
        for cid,d in points.items():
            total=d['count']; satn=d['props'][p]; fail=total-satn
            nec=(satn==total and total>0); suf=(satn>0); conting=(satn>0 and fail>0)
            up=[oid for oid,od in points.items() if le(vec(d['resource']),vec(od['resource']))]
            supup=all(points[oid]['props'][p]==points[oid]['count'] for oid in up)
            label='necessary' if nec else ('implementation_contingent' if conting else 'insufficient')
            per[cid]={'count':total,'satisfy':satn,'fail':fail,'label':label,
                'classification':{'necessary':nec,'sufficient':suf,'implementation_contingent':conting,'resource_bound_sufficient':supup,
                                  'status':'necessary' if nec else ('implementation_contingent' if conting else 'insufficient')},
                'necessary_at_point':nec,'sufficient_at_point':suf,'implementation_contingent':conting,'sufficient_upward_bound':supup,
                'satisfying_witness':d['witness_sat'].get(p),'failing_witness':d['witness_fail'].get(p),'on_pareto_frontier':cid in frontier}
        rows=[{'class':cid,'resource':points[cid]['resource'],'satisfy':points[cid]['props'][p],'count':points[cid]['count'],
               'necessary_at_point':per[cid]['necessary_at_point'],'sufficient_at_point':per[cid]['sufficient_at_point'],
               'implementation_contingent':per[cid]['implementation_contingent'],'necessary_witness':points[cid]['witness_sat'].get(p)} for cid in frontier]
        fbm={d:{'min':min(points[c]['resource'][d] for c in frontier),'values':sorted({points[c]['resource'][d] for c in frontier}),
                'argmin_classes':sorted(c for c in frontier if points[c]['resource'][d]==min(points[o]['resource'][d] for o in frontier))} for d in DIMS} if frontier else {}
        atlas[p]={'points':per,'pareto_frontier':frontier,'frontier_rows':rows,'dominated_points':dominated,'frontier_by_dimension':fbm,
                  'minimal_satisfying_witness':rows[0] if rows else None,
                  'minimal_failing_withers_count':sum(1 for cid in points if per[cid]['fail']>0),
                  'sufficiency_points':[cid for cid in points if per[cid]['sufficient_upward_bound']],
                  'necessary_points':[cid for cid in points if per[cid]['necessary_at_point']],
                  'contingent_points':[cid for cid in points if per[cid]['implementation_contingent']]}
    return {'family_worlds':len(worlds),'family_orbits':len(orbits),'encoding_invariant':inv,
            'additional_classes':[e['class'] for e in extras],'resource_points':list(points.keys()),
            'point_count':len(points),'world_instances_total':len(worlds)+len(extras),'atlas':atlas,
            'resources':{cid:d['resource'] for cid,d in points.items()}}
# Adaptive recomputation from raw files and raw machine definitions
DATA_DIR=Path(__file__).resolve().parent/'data'
POLICIES={'passive':{'depths':(),'budget':0},'stage2_len3_budget3':{'depths':(3,),'budget':3},'variable_depth_budget4':{'depths':(3,4,5),'budget':4},'multistep_budget5':{'depths':(3,4,5),'budget':5}}
TARGETS=['00'+''.join(map(str,w)) for w in product((0,1),repeat=4)]
def _models(traces):
    out=[]
    for n in (1,2,3):
        for outs in product((0,1),repeat=n):
            for trans in product(range(n),repeat=2*n):
                delta=[list(trans[2*i:2*i+2]) for i in range(n)]; ok=True
                for w,seq in traces.items():
                    st=0
                    if str(outs[st])!=seq[0]: ok=False; break
                    for i,ch in enumerate(w):
                        st=delta[st][int(ch)]
                        if str(outs[st])!=seq[i+1]: ok=False; break
                    if not ok: break
                if ok: out.append((n,delta,outs))
    return out
def _sim(m,w,full=False):
    n,delta,out=m; st=0; vals=[str(out[st])]
    for ch in w: st=delta[st][int(ch)]; vals.append(str(out[st]))
    return ''.join(vals) if full else str(out[st])
def _indep_trace_table(delta,out,maxlen=6):
    """Independent Moore trace table from raw delta/output tables."""
    tr={}
    for L in range(maxlen+1):
        for w in product((0,1),repeat=L):
            st=0; seq=[str(out[st])]
            for a in w:
                st=delta[st][int(a)]; seq.append(str(out[st]))
            tr[''.join(map(str,w))]=''.join(seq)
    return tr
def _indep_terminal_scc_count(delta):
    """Independent SCC/terminal-SCC count over all states including unreachable ones."""
    n=len(delta); adj=[set(int(v) for v in row) for row in delta]
    reach=[[False]*n for _ in range(n)]
    for s in range(n):
        reach[s][s]=True; st=[s]
        while st:
            u=st.pop()
            for v in adj[u]:
                if not reach[s][v]: reach[s][v]=True; st.append(v)
    comps=[]; used=set()
    for u in range(n):
        if u in used: continue
        C={v for v in range(n) if reach[u][v] and reach[v][u]}
        used|=C; comps.append(C)
    term=0
    for C in comps:
        if all(v in C for u in C for v in adj[u]): term+=1
    return term
def _indep_reachable(delta):
    seen={0}; st=[0]
    while st:
        u=st.pop()
        for a in (0,1):
            v=int(delta[u][a])
            if v not in seen: seen.add(v); st.append(v)
    return seen
def _validate_case_hidden(cid,c):
    """Recompute every derived hidden field from raw delta/output; compare stored fields."""
    errs=[]
    if not isinstance(c,dict) or 'delta' not in c or 'output' not in c:
        return None,['hidden_schema:'+cid]
    delta=c['delta']; out=c['output']
    if not isinstance(delta,list) or len(delta)==0 or not isinstance(out,list) or len(out)!=len(delta):
        return None,['hidden_shape:'+cid]
    n=len(delta)
    if any(not (isinstance(row,list) and len(row)==2 and all(isinstance(v,int) and not isinstance(v,bool) and 0<=v<n for v in row)) for row in delta):
        return None,['hidden_delta:'+cid]
    if any(v not in (0,1) or isinstance(v,bool) for v in out):
        return None,['hidden_output:'+cid]
    table=_indep_trace_table(delta,out,6)
    qout={q:table[q][-1] for q in TARGETS}
    tscc=_indep_terminal_scc_count(delta)
    hclass='unique-terminal-scc' if tscc==1 else 'multiple-terminal-scc'
    rc={'n_states':n,'delta':delta,'output':out,'query_outputs':qout,'full_traces_up_to_6':table,'terminal_scc_count':tscc,'hidden_class':hclass}
    for k,v in [('n_states',n),('query_outputs',qout),('full_traces_up_to_6',table),('terminal_scc_count',tscc),('hidden_class',hclass)]:
        if c.get(k)!=v: errs.append('hidden_derived:%s:%s'%(cid,k))
    return rc,errs
def _recompute_hidden(hid):
    errs=[]; out={}
    if not isinstance(hid,dict) or not isinstance(hid.get('cases'),dict): return None,['hidden_top']
    for cid,c in hid['cases'].items():
        rc,e=_validate_case_hidden(cid,c); errs+=e
        if rc is not None: out[cid]=rc
    return {'cases':out},errs
def _validate_public(pub,hid,main_pub,adv_pub,main_hid,adv_hid):
    errs=[]
    if not all(isinstance(x,dict) and isinstance(x.get('cases'),(list,dict)) for x in [pub,main_pub,adv_pub,main_hid,adv_hid]): return ['raw_schema']
    if len(main_pub['cases'])!=18: errs.append('main_public_count')
    if len(adv_pub['cases'])!=14: errs.append('adv_public_count')
    if pub['cases']!=main_pub['cases']+adv_pub['cases']: errs.append('combined_public_not_merge')
    if set(hid['cases'])!={c['case_id'] for c in pub['cases']}: errs.append('public_hidden_ids')
    if hid['cases']!={**main_hid['cases'],**adv_hid['cases']}: errs.append('combined_hidden_not_merge')
    init_words={''.join(map(str,w)) for L in range(3) for w in product((0,1),repeat=L)}
    for rec in pub['cases']:
        cid=rec.get('case_id')
        if set(rec.keys())!={'case_id','max_initial_depth','queries','initial_traces'}: errs.append('public_schema:'+str(cid))
        if rec.get('max_initial_depth')!=2: errs.append('public_depth:'+str(cid))
        if rec.get('queries')!=TARGETS: errs.append('public_queries:'+str(cid))
        if set(rec.get('initial_traces',{}).keys())!=init_words: errs.append('initial_trace_keys:'+str(cid))
        t=hid['cases'].get(cid)
        if t is None: errs.append('public_missing_truth:'+str(cid)); continue
        exp={w:t['full_traces_up_to_6'][w] for w in init_words}
        if rec.get('initial_traces')!=exp: errs.append('public_initial_transcripts:'+str(cid))
    return errs
def _expected_queries(rec,hid,policy):
    spec=POLICIES[policy]
    if spec['budget']<=0: return []
    pool=[''.join(map(str,w)) for L in spec['depths'] for w in product((0,1),repeat=L)]
    models=_models(rec['initial_traces']); used=[]
    for _ in range(spec['budget']):
        tvecs=[tuple(_sim(m,q) for q in rec['queries']) for m in models]
        if policy!='multistep_budget5' and len(set(tvecs))<=1: break
        best=None
        for w in pool:
            qt=[_sim(m,w,True) for m in models]; groups={}
            for idx,tr in enumerate(qt): groups.setdefault(tr,[]).append(idx)
            if len(groups)<=1: continue
            score=sum(len(idxs)**2-len({tvecs[i] for i in idxs}) for idxs in groups.values())
            metric=(score,len(groups),-len(w),w)
            if best is None or metric<best[0]: best=(metric,w)
        if best is None: break
        w=best[1]; used.append(w)
        resp=hid['full_traces_up_to_6'][w]
        models=[m for m in models if _sim(m,w,True)==resp]
        if not models: break
    return used
def _recalc_eval(pub,hid,preds,trans,policy):
    spec=POLICIES[policy]; pool={''.join(map(str,w)) for L in spec['depths'] for w in product((0,1),repeat=L)}
    valid_ids={rec['case_id'] for rec in pub['cases']}
    by={}
    for t in trans:
        if set(t.keys())!={'case_id','word'} or t['case_id'] not in valid_ids: raise ValueError('transcript_schema')
        by.setdefault(t['case_id'],[]).append(t['word'])
    if set(preds.keys())!=valid_ids: raise ValueError('prediction_case_ids')
    cases={}; cu=cc=ca=wc=uc=ac=ab=wcase=inw=outw=0
    for rec in pub['cases']:
        cid=rec['case_id']; truth=hid['cases'][cid]; pr=preds.get(cid,{}); used=by.get(cid,[])
        if len(used)>spec['budget'] or any(w not in pool for w in used) or any(w in rec['queries'] for w in used) or len(used)!=len(pr.get('queries_used',[])) or pr.get('queries_used',[])!=used:
            raise ValueError('policy_violation')
        if _expected_queries(rec,truth,policy)!=used:
            raise ValueError('policy_query_sequence')
        evidence=dict(rec['initial_traces'])
        for w in used:
            if w not in truth['full_traces_up_to_6']: raise ValueError('bad_query')
            evidence[w]=truth['full_traces_up_to_6'][w]
        models=_models(evidence); qp=pr.get('query_predictions',{}); u=c=a=w=0; failed=False
        if pr.get('compatible_models')!=len(models): raise ValueError('compatible_models')
        if set(qp.keys())!=set(rec['queries']): raise ValueError('prediction_keys')
        for q in rec['queries']:
            vals=sorted({_sim(m,q) for m in models})
            if not models: st='abstain'; val={'status':'abstain','values':[]}
            elif len(vals)==1: st='unique'; val={'status':'unique','values':vals}
            else: st='compatible_set'; val={'status':'compatible_set','values':vals}
            if qp.get(q)!=val: raise ValueError('prediction_mismatch')
            if st=='unique':
                cu+=1
                if vals[0]==truth['query_outputs'][q]: u+=1
                else: w+=1; failed=True
            elif st=='compatible_set':
                cc+=1
                if truth['query_outputs'][q] in vals: c+=1
                else: w+=1; failed=True
            else: ca+=1; a+=1
        wc+=w; inclass=truth['n_states']<=3
        if failed:
            wcase+=1; status='wrong'
            if inclass: inw+=w
            else: outw+=w
        elif a>0: ab+=1; status='abstention'
        elif c>0: ac+=1; status='compatible_set_ambiguity'
        else: uc+=1; status='unique_recovery'
        cases[cid]={'status':status,'unique_cells':u,'compatible_cells':c,'abstain_cells':a,'wrong_cells':w,'compatible_models':len(models),'queries_used':used,'in_class':inclass}
    return {'policy':policy,'config':spec,'cases':cases,'summary':{'total_cases':len(pub['cases']),'unique_recovery_cases':uc,'compatible_set_ambiguity_cases':ac,'abstention_cases':ab,'wrong_cases':wcase,'in_class_wrong_cells':inw,'out_of_class_wrong_cells':outw,'cell_unique':cu,'cell_compatible_set':cc,'cell_abstain':ca,'wrong_cells':wc,'total_queries_used':len(trans),'compatible_model_counts':{cid:preds.get(cid,{}).get('compatible_models') for cid in preds}}}
def _pair_cert(n,a,b):
    same_reach=all(a['delta'][s]==b['delta'][s] and a['output'][s]==b['output'][s] for s in range(n))
    same_traces=(a['full_traces_up_to_6']==b['full_traces_up_to_6'])
    reach_b=_indep_reachable(b['delta']); unr=sorted(set(range(b['n_states']))-reach_b)
    tscc=[a['terminal_scc_count'],b['terminal_scc_count']]; cls=[a['hidden_class'],b['hidden_class']]
    return {'pair':f'n{n}_vs_n{n+1}','same_reachable_behavior':bool(same_reach),'same_full_traces_up_to_6':bool(same_traces),
            'unreachable_states_b':unr,'terminal_scc_counts':tscc,'hidden_classes':cls,
            'no_bounded_query_resolves_class':bool(same_reach and same_traces and unr==[n] and tscc[0]!=tscc[1])}
def _sha_file(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _check_manifest(base,man):
    errs=[]
    expected_files={
      'passive':{'predictions':'adaptive3_passive_predictions.json','transcript':'adaptive3_passive_transcript.json','eval':'adaptive3_passive_eval.json','budgets':'adaptive3_passive_budgets.json'},
      'stage2_len3_budget3':{'predictions':'adaptive3_stage2_len3_budget3_predictions.json','transcript':'adaptive3_stage2_len3_budget3_transcript.json','eval':'adaptive3_stage2_len3_budget3_eval.json','budgets':'adaptive3_stage2_len3_budget3_budgets.json'},
      'variable_depth_budget4':{'predictions':'adaptive3_variable_depth_budget4_predictions.json','transcript':'adaptive3_variable_depth_budget4_transcript.json','eval':'adaptive3_variable_depth_budget4_eval.json','budgets':'adaptive3_variable_depth_budget4_budgets.json'},
      'multistep_budget5':{'predictions':'adaptive3_multistep_budget5_predictions.json','transcript':'adaptive3_multistep_budget5_transcript.json','eval':'adaptive3_multistep_budget5_eval.json','budgets':'adaptive3_multistep_budget5_budgets.json'}}
    if man.get('files')!=expected_files: errs.append('manifest_files')
    for pol,names in expected_files.items():
        for kind,fn in names.items():
            if not (base/fn).exists(): errs.append('missing_raw:'+fn)
    evh=man.get('evaluations_sha256',{})
    if set(evh)!=set(POLICIES): errs.append('manifest_eval_keys')
    else:
        for pol,h in evh.items():
            fn=expected_files[pol]['eval']
            if not (base/fn).exists() or _sha_file(base/fn)!=h: errs.append('manifest_eval_hash:'+pol)
    raw_expected={'adaptive3_main_public.json','adaptive3_main_hidden.json','adaptive3_adv_public.json','adaptive3_adv_hidden.json','adaptive3_combined_public.json','adaptive3_combined_hidden.json'}|{fn for names in expected_files.values() for fn in names.values()}
    rawh=man.get('raw_file_sha256')
    if not isinstance(rawh,dict) or set(rawh)!=raw_expected: errs.append('manifest_raw_keys')
    else:
        for fn,h in rawh.items():
            if not (base/fn).exists() or _sha_file(base/fn)!=h: errs.append('manifest_raw_hash:'+fn)
    if man.get('main_cases')!=18 or man.get('adversarial_cases')!=14 or man.get('combined_cases')!=32: errs.append('manifest_counts')
    if not isinstance(man.get('protocol'),str) or 'length3/4/5' not in man['protocol'] or 'length6' not in man['protocol']: errs.append('manifest_protocol')
    aud=man.get('observer_static_audits',{}).get('adaptive3_observer.py',{})
    if aud.get('no_secret_access') is not True or aud.get('no_local_imports') is not True: errs.append('observer_audit')
    return errs
_EVAL_CACHE={}
def _visual_metadata():
    import hashlib,re
    out={}
    bp=ROOT/'notes/sustained_organization/stage1/stage2/visualizations/boundary_table.svg'
    bs=bp.read_text(); m=re.search(r'<metadata>(.*?)</metadata>',bs)
    rectw=[int(x) for x in re.findall(r'<rect x="285" y="\d+" width="(\d+)" height="30"',bs)]
    vb=re.search(r'viewBox="0 0 (\d+) (\d+)"',bs)
    out['boundary_table']={'file':'notes/sustained_organization/stage1/stage2/visualizations/boundary_table.svg','sha256':hashlib.sha256(bp.read_bytes()).hexdigest(),
      'metadata':json.loads(m.group(1)) if m else None,'viewBox':[int(vb.group(1)),int(vb.group(2))] if vb else None,
      'bar_widths':rectw,'max_bar_width':max(rectw) if rectw else None,'has_all_six_properties':all(k in bs for k in ['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability'])}
    files={}
    for name in ['tradeoff_frontiers.svg','adaptive_policy_comparison.svg','nonidentifiability_pairs.svg']:
        fp=ROOT/'notes/sustained_organization/stage1/stage2/stage3/visualizations'/name
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':hashlib.sha256(fp.read_bytes()).hexdigest(),'metadata':json.loads(mm.group(1)) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage3_svgs']=files; out['stage3_svg_count']=len(files)
    return out
def verify_package(pkg):
    errs=[]; s=pkg.get('summary',{})
    if pkg.get('ok') is not True or pkg.get('stage')!=3 or pkg.get('baseline')!=BASELINE: errs.append('header')
    if not isinstance(pkg.get('scope'),str) or '18,688' not in pkg.get('scope',''): errs.append('scope')
    norm=lambda o: json.loads(json.dumps(o))
    at=norm(_build_atlas()); pat=pkg.get('atlas',{})
    if at!=pat: errs.append('atlas_mismatch')
    exp_fixed={'family_worlds':18688,'family_orbits':2287,'encoding_invariant':True,'resource_points':14,'world_instances_total':18690,'property_count':6,'policy_count':4,'all_properties_have_frontier':True,'all_policies_zero_in_class_wrong':True,'improved_policy_count':2,'unreachable_pair_count':4,'all_unreachable_pairs_certified':True}
    for k,v in exp_fixed.items():
        if s.get(k)!=v: errs.append('summary_fixed:'+k)
    if at['family_worlds']!=s.get('family_worlds') or at['family_orbits']!=s.get('family_orbits') or at['encoding_invariant']!=s.get('encoding_invariant') or at['point_count']!=s.get('resource_points') or at['world_instances_total']!=s.get('world_instances_total') or len(PROPS)!=s.get('property_count'): errs.append('atlas_summary')
    if s.get('all_properties_have_frontier') is not True or s.get('improved_policy_count',0)<1: errs.append('atlas_flags')
    if 'necessary_lower_bound' in json.dumps(pkg): errs.append('scalar_lower_bound_present')
    try:
        vm=_visual_metadata(); pvm=pkg.get('visual_metadata',{})
        if norm(vm)!=norm(pvm): errs.append('visual_metadata')
        bt=vm['boundary_table']
        if not bt['metadata'] or bt['metadata'].get('denominator')!=18688 or bt['metadata'].get('corrected') is not True or bt['metadata'].get('max_bar_width')!=560 or bt['max_bar_width'] is None or bt['max_bar_width']>560 or bt['viewBox']!=[950,560] or not bt['has_all_six_properties'] or (bt['bar_widths'] and len(bt['bar_widths'])!=6): errs.append('boundary_table_metadata')
        if vm['stage3_svg_count']<3 or any(not f.get('bytes',0) or not f.get('metadata') for f in vm['stage3_svgs'].values()): errs.append('stage3_visualizations')
    except Exception as e: errs.append('visual_metadata_read:'+str(e))
    for p in PROPS:
        ps=pkg.get('property_summary',{}).get(p,{}); aa=at['atlas'][p]
        for k in ('pareto_frontier','frontier_by_dimension','minimal_satisfying_witness','necessary_points','contingent_points','sufficiency_points'):
            if norm(ps.get(k))!=norm(aa[k]): errs.append('prop_summary:%s:%s'%(p,k))
        if ps.get('point_count')!=len(aa['points']): errs.append('prop_point_count:'+p)
    base=DATA_DIR
    try:
        pub=json.loads((base/'adaptive3_combined_public.json').read_text())
        raw_hid=json.loads((base/'adaptive3_combined_hidden.json').read_text())
        main_pub=json.loads((base/'adaptive3_main_public.json').read_text())
        adv_pub=json.loads((base/'adaptive3_adv_public.json').read_text())
        main_raw=json.loads((base/'adaptive3_main_hidden.json').read_text())
        adv_raw=json.loads((base/'adaptive3_adv_hidden.json').read_text())
        ad_file=json.loads((base/'adaptive3_summary.json').read_text())
    except Exception as e: return False,{'errors':errs+['load:'+str(e)]}
    clean_hid,herr=_recompute_hidden(raw_hid); main_clean,mherr=_recompute_hidden(main_raw); adv_clean,aherr=_recompute_hidden(adv_raw)
    errs+=herr+mherr+aherr
    if main_clean is not None and adv_clean is not None: errs+=_validate_public(pub,clean_hid,main_pub,adv_pub,main_clean,adv_clean)
    man=ad_file.get('manifest',{})
    errs+=_check_manifest(base,man)
    if norm(pkg.get('adaptive_lab',{}).get('manifest'))!=norm(man): errs.append('pkg_manifest')
    evals={}
    for pol,spec in POLICIES.items():
        try:
            preds=json.loads((base/f'adaptive3_{pol}_predictions.json').read_text())['predictions']
            trans=json.loads((base/f'adaptive3_{pol}_transcript.json').read_text())['transcript']
            budgets=json.loads((base/f'adaptive3_{pol}_budgets.json').read_text())
            evfile=json.loads((base/f'adaptive3_{pol}_eval.json').read_text())
        except Exception as e: errs.append('policy_file:'+pol); continue
        ek=(pol,hashlib.sha256(json.dumps([pub,clean_hid,preds,trans],sort_keys=True).encode()).hexdigest())
        comp=_EVAL_CACHE.get(ek)
        if comp is None:
            try: comp=_recalc_eval(pub,clean_hid,preds,trans,pol)
            except Exception as e: errs.append('recalc_eval:'+pol+':'+str(e)); continue
            _EVAL_CACHE[ek]=comp
        evals[pol]=comp
        if norm(evfile)!=norm(comp): errs.append('eval_file:'+pol)
        if norm(pkg.get('adaptive_lab',{}).get('summary',{}).get('policies',{}).get(pol))!=norm(comp['summary']): errs.append('pkg_policy_eval:'+pol)
        if norm(budgets.get('config'))!=norm(spec): errs.append('budget_cfg:'+pol)
        bc={cid:sum(1 for t in trans if t['case_id']==cid) for cid in clean_hid['cases']}
        if budgets.get('budgets')!=bc: errs.append('budgets:'+pol)
    if len(evals)==4:
        if not all(v['summary']['in_class_wrong_cells']==0 for v in evals.values()): errs.append('in_class_wrong')
        improved=[p for p in ('variable_depth_budget4','multistep_budget5') if evals[p]['summary']['cell_compatible_set']<evals['stage2_len3_budget3']['summary']['cell_compatible_set'] and evals[p]['summary']['out_of_class_wrong_cells']<evals['stage2_len3_budget3']['summary']['out_of_class_wrong_cells']]
        if not improved: errs.append('no_improved_policy')
        exp_metrics={
          'passive':{'cell_compatible_set':341,'out_of_class_wrong_cells':4,'in_class_wrong_cells':0,'unique_recovery_cases':8,'compatible_set_ambiguity_cases':21,'abstention_cases':0,'cell_unique':171,'cell_abstain':0,'total_queries_used':0,'total_cases':32},
          'stage2_len3_budget3':{'cell_compatible_set':80,'out_of_class_wrong_cells':36,'in_class_wrong_cells':0,'unique_recovery_cases':10,'compatible_set_ambiguity_cases':17,'abstention_cases':0,'cell_unique':432,'cell_abstain':0,'total_queries_used':71,'total_cases':32},
          'variable_depth_budget4':{'cell_compatible_set':0,'out_of_class_wrong_cells':0,'in_class_wrong_cells':0,'unique_recovery_cases':27,'compatible_set_ambiguity_cases':0,'abstention_cases':5,'cell_unique':432,'cell_abstain':80,'total_queries_used':51,'total_cases':32},
          'multistep_budget5':{'cell_compatible_set':0,'out_of_class_wrong_cells':0,'in_class_wrong_cells':0,'unique_recovery_cases':27,'compatible_set_ambiguity_cases':0,'abstention_cases':5,'cell_unique':432,'cell_abstain':80,'total_queries_used':52,'total_cases':32}}
        for pol,md in exp_metrics.items():
            for k,v in md.items():
                if evals[pol]['summary'].get(k)!=v: errs.append('expected_metric:%s:%s'%(pol,k))
        certs=[_pair_cert(n,clean_hid['cases'][f's3pair_{n}_{n+1}_a'],clean_hid['cases'][f's3pair_{n}_{n+1}_b']) for n in (2,3,4,5)]
        if not all(c['no_bounded_query_resolves_class'] for c in certs): errs.append('pairs')
        expected_summary={'policies':{p:evals[p]['summary'] for p in POLICIES},'unreachable_pairs':certs,
          'stage2_baseline_published':{'compatible_cells':17,'out_of_class_wrong_cells':1,'in_class_wrong_cells':0},
          'policies_improving_both_vs_stage2_policy':improved,
          'zero_in_class_wrong_all':all(v['summary']['in_class_wrong_cells']==0 for v in evals.values())}
        if norm(ad_file.get('summary'))!=norm(expected_summary): errs.append('ad_summary')
        if norm(ad_file.get('unreachable_pairs'))!=norm(certs): errs.append('ad_pairs_file')
        if norm(pkg.get('adaptive_lab',{}).get('summary'))!=norm(expected_summary): errs.append('pkg_ad_summary')
        if norm(pkg.get('adaptive_lab',{}).get('unreachable_pairs'))!=norm(certs): errs.append('pair_block')
        if norm(pkg.get('adaptive_lab'))!=norm(ad_file): errs.append('pkg_ad_full')
        exp_mirror={'passive_cell_compatible':evals['passive']['summary']['cell_compatible_set'],'stage2_policy_cell_compatible':evals['stage2_len3_budget3']['summary']['cell_compatible_set'],
          'variable_cell_compatible':evals['variable_depth_budget4']['summary']['cell_compatible_set'],'multistep_cell_compatible':evals['multistep_budget5']['summary']['cell_compatible_set'],
          'passive_out_wrong':evals['passive']['summary']['out_of_class_wrong_cells'],'stage2_policy_out_wrong':evals['stage2_len3_budget3']['summary']['out_of_class_wrong_cells'],
          'variable_out_wrong':evals['variable_depth_budget4']['summary']['out_of_class_wrong_cells'],'multistep_out_wrong':evals['multistep_budget5']['summary']['out_of_class_wrong_cells'],
          'all_policies_zero_in_class_wrong':all(v['summary']['in_class_wrong_cells']==0 for v in evals.values()),'improved_policy_count':len(improved)}
        for k,v in exp_mirror.items():
            if s.get(k)!=v: errs.append('summary:'+k)
        if s.get('unreachable_pair_count')!=len(certs) or s.get('all_unreachable_pairs_certified') is not True: errs.append('pair_summary')
        ad_sum=ad_file.get('summary',{})
        if ad_sum.get('stage2_baseline_published')!=expected_summary['stage2_baseline_published']: errs.append('stage2_baseline_published')
        if ad_sum.get('policies_improving_both_vs_stage2_policy')!=improved: errs.append('improved_list')
        if ad_sum.get('zero_in_class_wrong_all') is not True: errs.append('zero_in_class_flag')
        if norm(ad_sum.get('unreachable_pairs'))!=norm(certs): errs.append('ad_unreachable_pairs_list')
        if pkg.get('adaptive_lab',{}).get('summary',{}).get('stage2_baseline_published')!=expected_summary['stage2_baseline_published']: errs.append('pkg_baseline')
        if pkg.get('adaptive_lab',{}).get('summary',{}).get('policies_improving_both_vs_stage2_policy')!=improved: errs.append('pkg_improved_list')
        if pkg.get('adaptive_lab',{}).get('summary',{}).get('zero_in_class_wrong_all') is not True: errs.append('pkg_zero_flag')
        if norm(pkg.get('adaptive_lab',{}).get('summary',{}).get('unreachable_pairs'))!=norm(certs): errs.append('pkg_pair_list_nested')
    return not errs,{'errors':errs}
def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'errors':info.get('errors',[])[:2]})
    add('header',lambda p:p.__setitem__('ok',False)); add('baseline',lambda p:p.__setitem__('baseline','x')); add('scope',lambda p:p.__setitem__('scope','nonsense'))
    add('family_worlds',lambda p:p['summary'].__setitem__('family_worlds',0)); add('family_orbits',lambda p:p['summary'].__setitem__('family_orbits',0))
    add('encoding',lambda p:p['summary'].__setitem__('encoding_invariant',False)); add('resource_points',lambda p:p['summary'].__setitem__('resource_points',0))
    add('world_instances',lambda p:p['summary'].__setitem__('world_instances_total',0)); add('policy_count',lambda p:p['summary'].__setitem__('policy_count',0))
    add('atlas_point_count',lambda p:p['atlas'].__setitem__('point_count',0))
    add('atlas_resources',lambda p:p['atlas']['resources']['ring_k2_d1'].__setitem__('communication_degree',99))
    add('atlas_prop_count',lambda p:p['atlas']['atlas']['repairable']['points']['ring_k2_d1'].__setitem__('count',0))
    add('atlas_satisfy',lambda p:p['atlas']['atlas']['repairable']['points']['ring_k2_d1'].__setitem__('satisfy',0))
    add('atlas_fail',lambda p:p['atlas']['atlas']['repairable']['points']['ring_k2_d1'].__setitem__('fail',0))
    add('atlas_label',lambda p:p['atlas']['atlas']['repairable']['points']['ring_k2_d1'].__setitem__('label','necessary'))
    add('atlas_classification',lambda p:p['atlas']['atlas']['repairable']['points']['ring_k2_d1']['classification'].__setitem__('necessary',True))
    add('atlas_suffup',lambda p:p['atlas']['atlas']['repairable']['points']['ring_k2_d1'].__setitem__('sufficient_upward_bound',True))
    add('atlas_witness_sat',lambda p:p['atlas']['atlas']['repairable']['points']['ring_k2_d1'].__setitem__('satisfying_witness',None))
    add('atlas_witness_fail',lambda p:p['atlas']['atlas']['repairable']['points']['ring_k2_d1'].__setitem__('failing_witness',None))
    add('atlas_frontier',lambda p:p['atlas']['atlas']['repairable'].__setitem__('pareto_frontier',[]))
    add('atlas_frontier_rows',lambda p:p['atlas']['atlas']['repairable'].__setitem__('frontier_rows',[]))
    add('atlas_fbm',lambda p:p['atlas']['atlas']['repairable']['frontier_by_dimension']['components'].__setitem__('min',99))
    add('atlas_dominated',lambda p:p['atlas']['atlas']['repairable'].__setitem__('dominated_points',{}))
    add('atlas_min_wit',lambda p:p['atlas']['atlas']['repairable'].__setitem__('minimal_satisfying_witness',None))
    add('atlas_fail_count',lambda p:p['atlas']['atlas']['repairable'].__setitem__('minimal_failing_withers_count',0))
    add('atlas_nec_points',lambda p:p['atlas']['atlas']['repairable'].__setitem__('necessary_points',[]))
    add('atlas_nec_periodic',lambda p:p['atlas']['atlas']['periodic_viable'].__setitem__('necessary_points',['centralized_1site_2bit']))
    add('atlas_cont_points',lambda p:p['atlas']['atlas']['repairable'].__setitem__('contingent_points',[]))
    add('prop_summary',lambda p:p['property_summary']['repairable'].__setitem__('pareto_frontier',[]))
    add('prop_point_count',lambda p:p['property_summary']['repairable'].__setitem__('point_count',0))
    add('prop_min_witness',lambda p:p['property_summary']['repairable'].__setitem__('minimal_satisfying_witness',None))
    add('policy_passive_cells',lambda p:p['summary'].__setitem__('passive_cell_compatible',0))
    add('policy_stage2_cells',lambda p:p['summary'].__setitem__('stage2_policy_cell_compatible',0))
    add('policy_var_cells',lambda p:p['summary'].__setitem__('variable_cell_compatible',99))
    add('policy_multi_cells',lambda p:p['summary'].__setitem__('multistep_cell_compatible',1))
    add('policy_outwrong',lambda p:p['summary'].__setitem__('variable_out_wrong',1))
    add('policy_inwrong',lambda p:p['summary'].__setitem__('all_policies_zero_in_class_wrong',False))
    add('policy_improved',lambda p:p['summary'].__setitem__('improved_policy_count',0))
    add('policy_unique',lambda p:p['adaptive_lab']['summary']['policies']['variable_depth_budget4'].__setitem__('unique_recovery_cases',0))
    add('policy_queries',lambda p:p['adaptive_lab']['summary']['policies']['passive'].__setitem__('total_queries_used',1))
    add('pairs_block',lambda p:p['adaptive_lab']['unreachable_pairs'].pop())
    add('pair_count',lambda p:p['summary'].__setitem__('unreachable_pair_count',0))
    add('pair_cert_tscc',lambda p:p['adaptive_lab']['unreachable_pairs'][0]['terminal_scc_counts'].__setitem__(1,9))
    add('ad_baseline',lambda p:p['adaptive_lab']['summary']['stage2_baseline_published'].__setitem__('compatible_cells',99))
    add('ad_zero_flag',lambda p:p['adaptive_lab']['summary'].__setitem__('zero_in_class_wrong_all',False))
    add('ad_improved_list',lambda p:p['adaptive_lab']['summary'].__setitem__('policies_improving_both_vs_stage2_policy',[]))
    add('ad_pair_nested_list',lambda p:p['adaptive_lab']['summary'].__setitem__('unreachable_pairs',[]))
    add('observer_audit',lambda p:p['adaptive_lab']['manifest']['observer_static_audits']['adaptive3_observer.py'].__setitem__('no_secret_access',False))
    add('manifest_main',lambda p:p['adaptive_lab']['manifest'].__setitem__('combined_cases',0))
    add('manifest_eval_hash',lambda p:p['adaptive_lab']['manifest']['evaluations_sha256'].__setitem__('passive','0'*64))
    add('manifest_file_map',lambda p:p['adaptive_lab']['manifest']['files']['passive'].__setitem__('eval','x.json'))
    add('manifest_raw_hash',lambda p:p['adaptive_lab']['manifest']['raw_file_sha256'].__setitem__('adaptive3_combined_hidden.json','0'*64))
    add('visual_boundary_denominator',lambda p:p['visual_metadata']['boundary_table']['metadata'].__setitem__('denominator',5606))
    add('visual_boundary_width',lambda p:p['visual_metadata']['boundary_table'].__setitem__('max_bar_width',999))
    add('visual_stage3_svg',lambda p:p['visual_metadata']['stage3_svgs']['tradeoff_frontiers.svg'].__setitem__('bytes',0))
    names=[t['mutation'] for t in tests]
    return {'count':len(tests),'unique_count':len(set(names)),'all_rejected':all(x['rejected'] for x in tests),'tests':tests}
