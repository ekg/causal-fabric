"""Independent verifier for Sustained Organization Stage 1."""
from __future__ import annotations
from itertools import product
import copy,json,re,hashlib
BASELINE='348152d5'
V={1,2}
def _cls(F):
    def reach(s):
        x=s
        for k in range(5):
            if x in V: return True
            x=F[x]
        return False
    def cyc(s):
        seen={}; p=[]
        while s not in seen:
            seen[s]=len(p); p.append(s); s=F[s]
        return p[seen[s]:]
    fixed=[s for s in range(4) if F[s]==s]
    cycles=[]; seen=set()
    for s in range(4):
        if s in seen: continue
        c=cyc(s)
        for x in c: seen.add(x)
        if len(c)>=2 and all(x in V for x in c): cycles.append(c)
    closed=all(F[s] in V for s in V)
    repair=all(reach(d) for s in V for d in (s^2,s^1))
    return {'closed':closed,'repair':repair,'static':bool([x for x in fixed if x in V]),'periodic':bool(cycles),
            'noise':any(len(cyc(s))==4 for s in range(4)),'F':list(F)}
def _enum():
    ws=[_cls(tuple(v)) for v in product(range(4),repeat=4)]
    c=lambda f:sum(1 for w in ws if f(w))
    return {'total_worlds':256,'distinction_closed':c(lambda w:w['closed']),'static_viable':c(lambda w:w['static']),
      'periodic_viable':c(lambda w:w['periodic']),'repairable':c(lambda w:w['repair']),
      'static_not_repairable':c(lambda w:w['static'] and not w['repair']),
      'periodic_not_repairable':c(lambda w:w['periodic'] and not w['repair']),
      'distinction_closed_not_repairable':c(lambda w:w['closed'] and not w['repair']),
      'repairable_not_distinction_closed':c(lambda w:w['repair'] and not w['closed']),
      'noise_full_cycle':c(lambda w:w['noise'])},ws
def _profile(rec):
    D=rec['max_depth']; traces=rec['traces']; words=[w for w in traces if len(w)==D]; out={}
    for d in range(D+1):
        prefs=sorted({w[:d] for w in words}); groups=set()
        for p in prefs:
            groups.add(tuple((w[d:],traces[w][-1]) for w in words if w.startswith(p)))
        out[str(d)]=len(groups)
    return out
def verify_package(pkg):
    errs=[]; s=pkg.get('summary',{})
    if pkg.get('ok') is not True or pkg.get('stage')!=1 or pkg.get('baseline')!=BASELINE: errs.append('header')
    es,ws=_enum()
    for k,v in es.items():
        if pkg.get('enumeration',{}).get('summary',{}).get(k)!=v: errs.append('enum:'+k)
        if s.get('world_count' if k=='total_worlds' else k)!=v: errs.append('summary_enum:'+k)
    # witnesses check
    for k,w in pkg.get('enumeration',{}).get('witnesses',{}).items():
        if not isinstance(w,dict) or 'F' not in w: errs.append('witness:'+k); continue
        F=tuple(w['F']); c=_cls(F)
        for key,val in [('closed',w.get('distinction_closed')),('repair',w.get('repairable')),('static',w.get('static_viable')),('periodic',w.get('periodic_viable_flag')),('noise',w.get('noise_full_cycle'))]:
            if c[key]!=val: errs.append('witness_cls:%s:%s'%(k,key))
    gen=pkg.get('generativity',{})
    def is_gen(role,F,actions,viable,seed=0,new_state=1):
        n=len(F); seen={seed}; st=[seed]
        while st:
            u=st.pop()
            for mp in actions.values():
                v=mp[u]
                if v not in seen: seen.add(v); st.append(v)
        if new_state not in seen or not (viable(seed) and viable(new_state)): return False
        if role[new_state]==role[seed] or F[new_state]!=new_state: return False
        d=actions['damage'][new_state]; r=actions['restore'][d]
        return role[r]==role[new_state] and viable(r)
    if gen.get('generativity_certificate') is not True: errs.append('generativity')
    # recompute control predicates from stored roles/F/actions
    try:
        rv=gen['controls']['static']; nv=gen['controls']['noise']
        # viable is seed/new role viable implicitly in stored controls; use role/F/actions check params
        def eval_ctl(ctl):
            role=ctl['role']; F=ctl['autonomous_F']; acts=ctl['actions']; n=len(F)
            seen={0}; st=[0]
            while st:
                u=st.pop()
                for mp in acts.values():
                    v=mp[u]
                    if v not in seen: seen.add(v); st.append(v)
            if 1 not in seen or role[1]==role[0] or F[1]!=1: return False
            d=acts['damage'][1]; r=acts['restore'][d]
            return role[r]==role[1]
        if rv.get('generative') is not eval_ctl(rv) or nv.get('generative') is not eval_ctl(nv): errs.append('generativity_controls')
        if eval_ctl(rv) is not False or eval_ctl(nv) is not False: errs.append('generativity_controls')
    except Exception: errs.append('generativity_controls_missing')
    if s.get('generativity_witness_true') is not True: errs.append('summary_gen')
    # Moore pipeline artifacts
    from pathlib import Path
    base=Path(__file__).resolve().parent/'data'
    try:
        pub=json.loads((base/'public_corpus.json').read_text()); hid=json.loads((base/'private/hidden_truth.json').read_text())
        obs={k:json.loads((base/f'observations_{k}.json').read_text()) for k in ('observer_a','observer_b')}
        ev={k:json.loads((base/f'evaluation_{k}.json').read_text()) for k in ('observer_a','observer_b')}
        adv=json.loads((base/'adversarial_evaluation.json').read_text()); pm=json.loads((base/'blinded_pipeline_manifest.json').read_text())
    except Exception as e:
        return False,{'errors':['pipeline_load:'+str(e)]}
    if len(pub['cases'])!=s.get('moore_cases'): errs.append('moore_count')
    for rec in pub['cases']:
        if set(rec.keys())!={'case_id','max_depth','traces'}: errs.append('public_schema')
        if not re.fullmatch(r'world_\d{2}',rec.get('case_id','')): errs.append('public_id')
        prof=_profile(rec)
        for k in obs:
            pr=obs[k]['cases'].get(rec['case_id'],{})
            if pr.get('residual_profile')!=prof: errs.append('profile:%s:%s'%(k,rec['case_id']))
            lb=pr.get('residual_lower_bound'); hs=hid['cases'][rec['case_id']]['n_states']
            if lb!=max(prof.values()) or not isinstance(lb,int) or lb>hs: errs.append('lower_bound:%s:%s'%(k,rec['case_id']))
            if 'hidden_repair_class_candidates' in pr or 'hidden_repair_class' in pr: errs.append('unexpected_hidden_prediction:%s:%s'%(k,rec['case_id']))
        for k in ev:
            if ev[k]['summary']['profile_exact']!=18 or ev[k]['summary']['lower_bound_valid']!=18 or ev[k]['summary']['hidden_repair_prediction_absent']!=18 or ev[k]['summary']['hidden_repair_unique']!=0: errs.append('eval_summary:'+k)
    # independently recompute indistinguishable pair certificate from adversarial public+truth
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
    apr=json.loads((base/'adversarial_public_corpus.json').read_text()); aht=json.loads((base/'adversarial_truth.json').read_text())
    r0=next(c for c in apr['cases'] if c['case_id']=='pair_0'); r1=next(c for c in apr['cases'] if c['case_id']=='pair_1')
    same_tr=(r0['traces']==r1['traces']); c0=selfmaint(aht['cases']['pair_0']['delta']); c1=selfmaint(aht['cases']['pair_1']['delta'])
    if not (same_tr and c0!=c1): errs.append('pair_recompute')
    if not (aht['cases']['pair_0']['hidden_repair_class']==('self-maintaining' if c0 else 'not-self-maintaining') and aht['cases']['pair_1']['hidden_repair_class']==('self-maintaining' if c1 else 'not-self-maintaining')): errs.append('pair_structural_class')
    if adv.get('indistinguishable_pair_certified') is not True or adv.get('pair_certificate',{}).get('same_public_traces') is not same_tr or adv.get('pair_certificate',{}).get('different_hidden_classes') is not (c0!=c1): errs.append('pair_cert')
    # package summary must mirror independently loaded pipeline artifacts
    if pkg.get('moore_lab',{}).get('observer_summaries')!= {k:ev[k]['summary'] for k in ev}: errs.append('pkg_observer_summaries')
    for k in ('observer_a','observer_b'):
        sm=ev[k]['summary']
        for key,val in [('profile_exact','profile_exact'),('lower_bound_valid','lower_bound_valid')]:
            if s.get(k+'_'+key)!=sm[val]: errs.append('summary_mirror:'+k+'_'+key)
        if s.get(k+'_repair_abstain')!=sm['hidden_repair_prediction_absent']: errs.append('summary_mirror:'+k+'_repair_abstain')
        if s.get(k+'_repair_unique')!=sm['hidden_repair_unique']: errs.append('summary_mirror:'+k+'_repair_unique')
    if s.get('adversarial_pair_certified')!=adv['indistinguishable_pair_certified']: errs.append('summary_pair')
    if pkg.get('adversarial',{}).get('summary',{}).get('pair_certified')!=adv['indistinguishable_pair_certified']: errs.append('pkg_pair')
    # adversarial profile checks
    ap=json.loads((base/'adversarial_public_corpus.json').read_text()); ah=json.loads((base/'adversarial_truth.json').read_text())
    for rec in ap['cases']:
        prof=_profile(rec); cid=rec['case_id']
        for k in ('observer_a','observer_b'):
            pr=adv['observers'][k]['predictions']['cases'][cid]
            if pr.get('residual_profile')!=prof or pr.get('residual_lower_bound')!=max(prof.values()) or max(prof.values())>ah['cases'][cid]['n_states']: errs.append('adv_prof:%s:%s'%(k,cid))
    # passive/active gap
    active=len({json.dumps(c['traces'],sort_keys=True) for c in pub['cases']})
    for w in ('0000','1111'):
        passive=len({c['traces'][w] for c in pub['cases']})
        if s.get('active_classes')!=active: errs.append('active_classes')
        if w=='0000' and s.get('passive_word_0000_classes')!=passive: errs.append('passive0')
        if w=='1111' and s.get('passive_word_1111_classes')!=passive: errs.append('passive1')
    # static observer audit
    for k in ('observer_a','observer_b'):
        a=pm.get('observer_static_audits',{}).get(k+'.py',{})
        if not (a.get('no_local_imports') and a.get('no_secret_access')): errs.append('audit:'+k)
    return not errs,{'errors':errs}
def verify_tamper_set(pkg):
    tests=[]
    def add(name,fn):
        bad=copy.deepcopy(pkg); fn(bad); ok,info=verify_package(bad); tests.append({'mutation':name,'rejected':not ok,'errors':info.get('errors',[])[:2]})
    add('header',lambda p:p.__setitem__('ok',False))
    add('baseline',lambda p:p.__setitem__('baseline','x'))
    add('enum_count',lambda p:p['enumeration']['summary'].__setitem__('repairable',0))
    add('summary_enum',lambda p:p['summary'].__setitem__('distinction_closed',0))
    add('witness_tamper',lambda p:p['enumeration']['witnesses']['static_nonrepairable'].__setitem__('repairable',True))
    add('gen_control',lambda p:p['generativity']['controls']['static'].__setitem__('generative',True))
    add('moore_count',lambda p:p['summary'].__setitem__('moore_cases',0))
    add('observer_exact',lambda p:p['summary'].__setitem__('observer_a_profile_exact',0))
    add('observer_lb',lambda p:p['summary'].__setitem__('observer_b_lower_bound_valid',0))
    add('repair_unique',lambda p:p['summary'].__setitem__('observer_a_repair_unique',1))
    add('pair_cert',lambda p:p['adversarial']['summary'].__setitem__('pair_certified',False))
    add('passive_classes',lambda p:p['summary'].__setitem__('passive_word_0000_classes',0))
    add('active_classes',lambda p:p['summary'].__setitem__('active_classes',0))
    return {'count':len(tests),'all_rejected':all(x['rejected'] for x in tests),'tests':tests}
